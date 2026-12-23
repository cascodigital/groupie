#!/usr/bin/env python3
"""Optional companion: serves the page and adds /np (what is playing) and /ctl (next/prev/play-pause, like/dislike).
Sources, in order: MPRIS on this machine (browsers, Spotify, local players), Music Assistant (any MA player, with the
next track), any Home Assistant media_player, and ListenBrainz playing-now as the last resort.
The Home Assistant token stays on the server; the browser never sees it.

  HASS_URL=http://homeassistant.local:8123 HASS_TOKEN=... python3 npserver.py
Open http://127.0.0.1:8777/?source=local
"""
import http.server, json, os, urllib.request, functools

ROOT = os.environ.get("NP_ROOT", os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PORT = int(os.environ.get("NP_PORT", "8777"))
C = {"HASS_TOKEN": os.environ.get("HASS_TOKEN", "")}
URL = os.environ.get("HASS_URL", "").rstrip("/")
HOST = os.environ.get("NP_HOST", "127.0.0.1")          # 0.0.0.0 to serve other devices (a TV, a tablet)
MA_URL = os.environ.get("MA_URL", "").rstrip("/")     # optional: Music Assistant (http://host:8095) + MA_TOKEN: now playing on ANY MA player, plus the next track
MA_TOKEN = os.environ.get("MA_TOKEN", "")
LB_USER = os.environ.get("LB_USER", "")              # optional: ListenBrainz playing-now as last source (web players, phones, Music Assistant)
FANART_KEY = os.environ.get("FANART_KEY", "")        # optional: handed to the page via /cfg when the browser has no key saved
RATE_HOOK = os.environ.get("RATE_HOOK", "")          # optional: URL that gets POST {"rating": "LIKE"|"DISLIKE"|"INDIFFERENT"}; shows the like/dislike buttons
PLAYERS = [p.strip() for p in os.environ.get("HASS_PLAYERS", "").split(",") if p.strip()]  # optional: only these media_players, in this order


_hs = {"t": 0, "v": []}
def hass():
    """any Home Assistant media_player that is playing music"""
    if not URL or not C["HASS_TOKEN"]:
        return None
    try:
        import time
        if time.time() - _hs["t"] < 1:          # several tabs/screens: one Home Assistant query per second, not one per client
            states = _hs["v"]
        else:
            get = lambda path: json.load(urllib.request.urlopen(urllib.request.Request(f"{URL}{path}", headers={"Authorization": "Bearer " + C["HASS_TOKEN"]}), timeout=5))
            # with a list: only those players (the full /api/states is hundreds of KB and loads HASS every 1.5 s)
            states = [get(f"/api/states/{p}") for p in PLAYERS] if PLAYERS else get("/api/states")
            _hs.update(t=time.time(), v=states)
        for d in states:
            a = d.get("attributes", {})
            if d["entity_id"].startswith("media_player.") and d.get("state") in ("playing", "paused") and a.get("media_artist") and a.get("media_title"):
                import datetime
                pos = a.get("media_position")
                if pos is not None and a.get("media_position_updated_at"):
                    up = datetime.datetime.fromisoformat(a["media_position_updated_at"])
                    pos = pos + (datetime.datetime.now(datetime.timezone.utc) - up).total_seconds()
                return {"playing": True, "artist": a["media_artist"], "track": a["media_title"], "album": a.get("media_album_name"),
                        "art": a.get("entity_picture"), "player": d["entity_id"], "paused": d.get("state") == "paused", "duration": a.get("media_duration"), "position": pos}
    except Exception:
        pass
    return None


def mpris():
    """whatever plays on this machine, via MPRIS (Linux)"""
    import subprocess, re
    try:
        names = subprocess.run(["gdbus", "call", "--session", "--dest", "org.freedesktop.DBus", "--object-path", "/org/freedesktop/DBus",
                                "--method", "org.freedesktop.DBus.ListNames"], capture_output=True, text=True, timeout=3).stdout
        for n in re.findall(r"'(org\.mpris\.MediaPlayer2\.[^']+)'", names):
            out = subprocess.run(["gdbus", "call", "--session", "--dest", n, "--object-path", "/org/mpris/MediaPlayer2", "--method",
                                  "org.freedesktop.DBus.Properties.GetAll", "org.mpris.MediaPlayer2.Player"], capture_output=True, text=True, timeout=3).stdout
            if "'PlaybackStatus': <'Playing'>" not in out and "'PlaybackStatus': <'Paused'>" not in out:
                continue
            paused = "'PlaybackStatus': <'Paused'>" in out
            def g(k):
                m = re.search(r"'" + re.escape(k) + r"""': <\[?(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""", out)
                return (m.group(1) if m.group(1) is not None else m.group(2)).replace("\\'", "'").replace('\\"', '"') if m else None
            if g("xesam:artist") and g("xesam:title"):
                ln = re.search(r"'mpris:length': <(?:int64|uint64)? ?(\d+)>", out)
                po = re.search(r"'Position': <(?:int64)? ?(\d+)>", out)
                return {"playing": True, "artist": g("xesam:artist"), "track": g("xesam:title"), "album": g("xesam:album"), "art": None, "player": n, "paused": paused,
                        "duration": int(ln.group(1))/1e6 if ln else None, "position": int(po.group(1))/1e6 if po else None}
    except Exception:
        pass
    return None


_ma = {"t": 0, "v": None}
def music_assistant():
    """Music Assistant HTTP API: the queue that is playing (any player: receivers, web player, phone), with the next item; cached 1 s"""
    import time, datetime
    if not MA_URL or not MA_TOKEN:
        return None
    if time.time() - _ma["t"] < 1:
        return _ma["v"]
    v = None
    try:
        r = urllib.request.Request(f"{MA_URL}/api", data=json.dumps({"command": "player_queues/all"}).encode(),
                                   headers={"Authorization": "Bearer " + MA_TOKEN, "Content-Type": "application/json"}, method="POST")
        # a web player paused from here may report "idle": keep it while it is the one on screen, as paused
        qs = [q for q in json.load(urllib.request.urlopen(r, timeout=5)) if q.get("current_item") and
              (q.get("state") in ("playing", "paused") or (q.get("state") == "idle" and H.last == "ma:" + q["queue_id"]))]
        qs.sort(key=lambda q: q["state"] != "playing")
        if qs:
            q = qs[0]
            def item(ci):
                mi = (ci or {}).get("media_item") or {}
                ar = next((a["name"] for a in mi.get("artists", []) if a.get("name")), "")   # main artist only: "Gorillaz, De La Soul" finds no photos
                return (ar, mi.get("name"), (mi.get("album") or {}).get("name")) if ar and mi.get("name") else None
            cur = item(q["current_item"])
            if cur:
                img = q["current_item"].get("image") or {}
                pos = q.get("elapsed_time")
                if pos is not None and q.get("elapsed_time_last_updated") and q["state"] == "playing":
                    pos += time.time() - q["elapsed_time_last_updated"]
                v = {"playing": True, "artist": cur[0], "track": cur[1], "album": cur[2],
                     "art": img.get("path") if img.get("remotely_accessible") else None, "player": "ma:" + q["queue_id"],
                     "paused": q["state"] != "playing", "duration": q["current_item"].get("duration"), "position": pos}
                mi = q["current_item"].get("media_item") or {}
                v["liked"] = True if mi.get("favorite") else ma_liked(mi.get("uri"))
                nx = item(q.get("next_item"))
                if nx:
                    v["next"] = {"artist": nx[0], "track": nx[1], "album": nx[2]}
    except Exception:
        v = _ma["v"]
    _ma.update(t=time.time(), v=v)
    return v


_fav = {}
def ma_liked(uri):
    """is this track a favorite in Music Assistant? (a provider uri resolves to the library item); cached per track"""
    if not uri:
        return None
    if uri not in _fav:
        try:
            r = urllib.request.Request(f"{MA_URL}/api", data=json.dumps({"command": "music/item_by_uri", "args": {"uri": uri}}).encode(),
                                       headers={"Authorization": "Bearer " + MA_TOKEN, "Content-Type": "application/json"}, method="POST")
            _fav[uri] = bool(json.load(urllib.request.urlopen(r, timeout=5)).get("favorite"))
        except Exception:
            return None
    return _fav[uri]


_lb = {"t": 0, "v": None}
def listenbrainz():
    """ListenBrainz playing-now (whatever scrobbles: web player, phone, Music Assistant); cached 4 s"""
    import time
    if not LB_USER:
        return None
    if time.time() - _lb["t"] < 4:
        return _lb["v"]
    v = None
    try:
        r = urllib.request.Request(f"https://api.listenbrainz.org/1/user/{urllib.request.quote(LB_USER)}/playing-now", headers={"User-Agent": "groupie-npserver"})
        ls = json.load(urllib.request.urlopen(r, timeout=5))["payload"]["listens"]
        if ls:
            m = ls[0]["track_metadata"]; ai = m.get("additional_info") or {}
            v = {"playing": True, "artist": m["artist_name"], "track": m["track_name"], "album": m.get("release_name"), "art": None,
                 "player": "listenbrainz", "paused": False, "duration": ai.get("duration") or (ai.get("duration_ms") or 0) / 1000 or None, "position": None}
    except Exception:
        v = _lb["v"]   # network error: keep the last value
    _lb.update(t=time.time(), v=v)
    return v


def control(player, cmd):
    import subprocess
    if cmd in ("like", "dislike", "unlike"):   # rating goes to your own hook (it decides which service and which track)
        if not RATE_HOOK:
            return False
        try:
            r = urllib.request.Request(RATE_HOOK, data=json.dumps({"rating": {"unlike": "INDIFFERENT"}.get(cmd, cmd.upper())}).encode(),
                                       headers={"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(r, timeout=45)
            _fav.clear(); _ma["t"] = 0   # the next /np reads the new state
            return True
        except Exception:
            return False
    if not player or cmd not in ("next", "prev", "playpause"):
        return False
    if player.startswith("ma:"):   # Music Assistant queue (web player, receivers): its own API, Home Assistant does not know this id
        c = {"next": "next", "prev": "previous", "playpause": "play_pause"}[cmd]
        if cmd == "playpause" and (_ma["v"] or {}).get("paused"):
            c = "resume"   # play_pause does not wake an idle web player; resume does
        try:
            r = urllib.request.Request(f"{MA_URL}/api", data=json.dumps({"command": "player_queues/" + c, "args": {"queue_id": player[3:]}}).encode(),
                                       headers={"Authorization": "Bearer " + MA_TOKEN, "Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(r, timeout=8)
            _ma["t"] = 0
            return True
        except Exception:
            return False
    if player.startswith("org.mpris."):
        meth = {"next": "Next", "prev": "Previous", "playpause": "PlayPause"}[cmd]
        r = subprocess.run(["gdbus", "call", "--session", "--dest", player, "--object-path", "/org/mpris/MediaPlayer2",
                            "--method", "org.mpris.MediaPlayer2.Player." + meth], capture_output=True, timeout=3)
        return r.returncode == 0
    svc = {"next": "media_next_track", "prev": "media_previous_track", "playpause": "media_play_pause"}[cmd]
    try:
        r = urllib.request.Request(f"{URL}/api/services/media_player/{svc}", data=json.dumps({"entity_id": player}).encode(),
                                   headers={"Authorization": "Bearer " + C["HASS_TOKEN"], "Content-Type": "application/json"}, method="POST")
        urllib.request.urlopen(r, timeout=8)
        return True
    except Exception:
        return False


class H(http.server.SimpleHTTPRequestHandler):
    last = None
    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/np"):
            m, a, h = mpris(), music_assistant(), hass()
            cands = [x for x in (m, a, h) if x]
            held = next((x for x in cands if x.get("player") == H.last), None)   # the player on screen was just paused: keep it (play must go back to it)
            if not held and not any(not x.get("paused") for x in cands):   # nothing playing here or in HASS: whatever ListenBrainz says is playing
                l = listenbrainz()
                if l:
                    cands.insert(0, l)
            body = next((x for x in cands if not x.get("paused")), held or (cands[0] if cands else {"playing": False}))
            H.last = body.get("player")
            raw = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(raw)
            return
        if self.path.startswith("/cfg"):
            raw = json.dumps({"fanartKey": FANART_KEY, "rate": bool(RATE_HOOK)}).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Cache-Control", "no-store"); self.end_headers()
            self.wfile.write(raw)
            return
        if self.path.startswith("/ctl"):
            from urllib.parse import urlparse, parse_qs
            cmd = parse_qs(urlparse(self.path).query).get("cmd", [""])[0]
            ok = control(H.last, cmd)
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok": ok, "player": H.last, "cmd": cmd}).encode())
            return
        return super().do_GET()


if __name__ == "__main__":
    http.server.ThreadingHTTPServer((HOST, PORT), functools.partial(H, directory=ROOT)).serve_forever()
