"""Home Assistant add-on entry point: options -> environment -> npserver."""
import json, os

o = json.load(open("/data/options.json"))
env = dict(os.environ,
           NP_ROOT="/app", NP_HOST="0.0.0.0", NP_PORT="8777",
           HASS_URL="http://supervisor/core", HASS_TOKEN=os.environ.get("SUPERVISOR_TOKEN", ""),
           HASS_PLAYERS=",".join(p for p in o.get("media_players") or [] if p),
           MA_URL=o.get("music_assistant_url") or "", MA_TOKEN=o.get("music_assistant_token") or "",
           LB_USER=o.get("listenbrainz_user") or "", FANART_KEY=o.get("fanart_key") or "")
print("groupie: serving on port 8777", "| MA" if env["MA_URL"] else "", "| HA players:", env["HASS_PLAYERS"] or "all", flush=True)
os.execvpe("python3", ["python3", "-u", "/app/companion/npserver.py"], env)
