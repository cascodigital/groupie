# groupie

**A Zune-inspired now playing screen for your TV that knows way too much about your favorite bands.**

groupie brings back the **Zune Now Playing** experience, the one from the Zune desktop software and the Zune HD: a slow mosaic of your album covers that dives into the artist when a song starts, with big artist photos, a drifting colour wash and one line of real trivia at a time.

![License](https://img.shields.io/badge/license-MIT-blue) ![Single HTML file](https://img.shields.io/badge/single_HTML_file-no_build-green) ![Free sources only](https://img.shields.io/badge/data-free_sources_only-green) ![Status](https://img.shields.io/badge/status-experimental-orange) ![Inspired by Zune](https://img.shields.io/badge/inspired_by-Zune_Now_Playing-ff6a00)

![Now playing: your play count over the band, tinted by the colour wash](media/preview.jpg)

> **What you need:** a free [ListenBrainz](https://listenbrainz.org) account that receives what you listen to
> (Spotify connects to it in ListenBrainz's settings; other players: see
> [Getting your music into ListenBrainz](#getting-your-music-into-listenbrainz)). That's all: groupie is a web page, there is
> nothing to install. Open [cascodigital.github.io/groupie](https://cascodigital.github.io/groupie/) on the computer
> connected to your TV, type your ListenBrainz user name, press **F** for full screen and play something.
> The dive into the artist starts when ListenBrainz learns what is playing: usually **about 30 s into the song** (that is
> how often most scrobblers report), so give the first song half a minute. For instant detection, see
> [the companion](#with-the-companion-instant-detection-and-player-controls).

### See it move

| A song starts: the mosaic dives into the artist | Playback: play count and colour wash |
|---|---|
| ![Mosaic diving into Linkin Park when Numb starts](media/dive.webp) | ![Linkin Park scene, colour wash shifting](media/scene.webp) |

Real screen captures of the page in Chrome, 1080p at 30 fps, real time, no edits. Full videos:
[real take](https://github.com/cascodigital/groupie/raw/main/media/demo.mp4) (the mosaic, then *Numb* starts 4 s in and
the page dives into the artist) and
[playback](https://github.com/cascodigital/groupie/raw/main/media/playback.mp4) (30 s from the middle of a song).

## Overview

Between 2006 and 2011, Microsoft's **Zune** software and the **Zune HD** had the most beautiful now playing screen
ever made: a wall of your album art that drifted and changed colour, and, once a song started, huge photos of the
artist with oversized Metro-style text fading across the screen, telling you where the band came from, what they
won and how many times you had played them. The Zune is gone, and nothing like that screen exists on the web today.
**groupie is a love letter to it.**

It is written from scratch and reproduces the visual language of the Zune Now Playing screen: the two modes (album-art mosaic and
artist mode), the mosaic tiles of different sizes, the zoom from a tile into the artist, the duotone colour wash over
greyscale photos, the slow one-line-at-a-time typography in uppercase and the diagonal and full-screen text layouts.

The difference: the Zune pulled artist data from Microsoft's own servers, which are long gone. groupie uses open data
instead, as one static HTML page. Your album covers and play counts come from
[ListenBrainz](https://listenbrainz.org), the current song from ListenBrainz or from a local player, photos from
fanart.tv, TheAudioDB and Wikimedia Commons, and the facts from Wikipedia and Wikidata, all fetched live from the
browser. No account besides ListenBrainz, no server, no build step, nothing paid.

## Features

- **Mosaic mode:** your most-played album covers in tiles of different sizes, swapping one by one under a colour
  wash that drifts across the screen. No text. This is the idle screen.
- **Now Playing mode:** when a song starts, the mosaic zooms into one tile, shows the right album cover, and dives
  into the artist: photos crossfade with a slow zoom, tinted by a colour wash that keeps changing.
- **One slow line at a time,** in different layouts: diagonal, a huge single word, stacked names, a full-screen fact,
  your play count running down the edge.
- **Real facts, fetched live:** tours, records, history, awards and nominations, from Wikipedia and Wikidata.
- **Your numbers:** total plays per artist from your own history.
- **One language, no mixing:** every fact comes in the language you chose (English by default, or Portuguese).
  With *Brazilian artists in Portuguese* on, Brazilian artists get Portuguese facts only. A thin article means fewer
  facts, never a fact in the other language.
- **Photo quality gate:** every photo is downloaded and measured; anything below 1280×720 or in portrait is dropped,
  so nothing is blown up on a big screen. Artists with fewer than 4 good photos stay on the mosaic.
- **Synced lyrics:** with the local player source, the current line from [LRCLIB](https://lrclib.net) follows the
  song in the bottom right, between the previous and the next line. When LRCLIB has several versions of a song,
  groupie keeps the one most of them agree with. Songs without timed lyrics show none.
- **Now playing panel** with cover, artist, album, track and progress; auto-hide or always visible.
- **Player controls** (previous / play-pause / next, arrow keys and space) with the optional companion.
- **Fast:** covers and photos live in the browser's Cache Storage; a second visit fills the screen in under 2 s.

![A real fact, one line at a time](media/fact.jpg)

![Mosaic](media/mosaic.jpg)

## How it works

```
                    ┌──────────────── ListenBrainz ────────────────┐
                    │  top releases · plays per artist · playing-now │
                    └──────┬───────────────────────────┬─────────────┘
                           │                           │
              Cover Art Archive                  current song ◄── or companion (/np): MPRIS +
                           │                           │       Music Assistant + Home Assistant
                           ▼                           ▼
                  ┌─────────────┐   song starts  ┌──────────────────────────────────┐
                  │   MOSAIC    │ ─────────────► │  artist: MusicBrainz → Wikidata    │
                  │ covers +    │                │  photos: fanart.tv · TheAudioDB ·  │
                  │ colour wash │ ◄───────────── │          Wikimedia Commons         │
                  └─────────────┘  < 4 photos /  │  facts:  Wikipedia + Wikidata      │
                                   nothing on    └────────────────┬─────────────────┘
                                                                  ▼
                                                  zoom into cover → photos + scenes
```

- **Covers and play counts:** ListenBrainz statistics (`/1/stats/user/{user}/releases` and `/artists`), first page
  first so the mosaic builds at once, the rest in parallel. Cached for 24 h in localStorage. Artists listed twice
  under the same name are summed.
- **Current song:** ListenBrainz `playing-now` every 5 s, or the companion's `/np` every 1.5 s. The companion asks,
  in order: MPRIS on its own computer, Music Assistant (any of its players, with the next track in the queue), Home
  Assistant, and ListenBrainz as the last resort.
- **Next track:** with Music Assistant, photos and cover of the next song in the queue are fetched about 20 s into the
  current one, so a track change goes straight from one artist to the next without waiting for the network. Already on
  the now playing screen, a new song stays there (only the photo and scenes change); it returns to the mosaic on pause or
  when the new artist has too few photos.
- **Album cover:** from your own statistics when the album is there (already in the mosaic cache), then by release
  MBID, then a MusicBrainz search. The dive waits up to 5 s for the cover and never shows a wrong one.
- **Photos:** fanart.tv and TheAudioDB first; if they already give enough good photos the dive starts at once and
  Commons is added in the background. Photo lists are cached for 7 days per artist.
- **Facts:** the artist's Wikidata item gives the exact Wikipedia article in each language; sentences are split,
  filtered (45–175 characters, no headings or citations) and ranked (years, numbers, tours, awards, charts).
  Wikidata awards and nominations become short lines.
- **Rate limits:** MusicBrainz requests go through a queue, one per 1.1 s, with retries. Image downloads are limited to
  12 at a time, large tiles first.

## Requirements

- A modern browser (Chromium, Firefox, Safari). A TV or second monitor in full screen is the intended display.
- A free [ListenBrainz](https://listenbrainz.org) account, with your player sending listens to it
  (see [Getting your music into ListenBrainz](#getting-your-music-into-listenbrainz)).
- Optional: a free personal API key from [fanart.tv](https://fanart.tv/get-an-api-key/) for HD artist photos.
- Optional, for the companion: Python 3.10+ (standard library only), Linux for MPRIS, a Home Assistant
  long-lived token for Home Assistant players. Or the [Home Assistant add-on](#home-assistant-add-on-easiest-way-to-get-the-companion), which needs neither.

## Quick start

**Try it now, nothing to install:** [cascodigital.github.io/groupie](https://cascodigital.github.io/groupie/) — type your
ListenBrainz user name in the settings panel (it opens on the first visit), press **F** and play something.

Or run it yourself: serve the folder with any static server and open it with your ListenBrainz user name:

```bash
git clone https://github.com/cascodigital/groupie.git
cd groupie
python3 -m http.server 8000
# open http://localhost:8000/?user=YOUR_LISTENBRAINZ_USER
```

Press **F** for full screen and play something. Settings are saved in the browser; next time just open the page.

### Home Assistant add-on (easiest way to get the companion)

If you run Home Assistant OS or Supervised, the companion is available as an add-on: no Python, no tokens for Home Assistant.

1. *Settings → Add-ons → Add-on Store → ⋮ → Repositories*, add `https://github.com/cascodigital/groupie` and close.
2. Find **groupie** in the store, install and start it.
3. Optional, in its *Configuration* tab: your ListenBrainz user name, the Music Assistant address and token
   (e.g. `http://homeassistant.local:8095`, token from *Settings → Profile* in Music Assistant), and the
   `media_player` entities to follow (empty = all).
4. On the TV browser open `http://<your-home-assistant>:8777/?source=local`, type your ListenBrainz user name if asked,
   press **F** and play something.

### With the companion (instant detection and player controls)

The companion is a small Python program (`companion/npserver.py`, standard library only, nothing to `pip install`)
that serves the page and tells it what is playing right now, with no 30 s delay, plus previous / play-pause / next.
It reads the song from, in order: players on the same computer (MPRIS, Linux), [Music Assistant](https://music-assistant.io),
Home Assistant, and ListenBrainz as the last resort. Use only the ones you have.

**Step by step:**

1. Get the files: `git clone https://github.com/cascodigital/groupie.git && cd groupie`
2. Pick your sources and get their tokens (all optional, combine as you like):
   - **Music Assistant** (best: any MA player, reported the moment the song changes, plus the next track):
     its address, e.g. `http://192.168.1.20:8095`, and a long-lived token from *Settings → Profile* in the MA web UI.
   - **Home Assistant:** its address and a long-lived token (*your profile → Security → Long-lived access tokens*).
   - **ListenBrainz:** just your user name.
3. Start it with the settings as **environment variables** on the same line (all of them in the
   [table below](#companion-variables)):

   ```bash
   MA_URL=http://192.168.1.20:8095 MA_TOKEN=your_ma_token \
   LB_USER=your_listenbrainz_user NP_HOST=0.0.0.0 \
   python3 companion/npserver.py
   ```
4. Open `http://<computer-ip>:8777/?user=YOUR_LISTENBRAINZ_USER&source=local` (on the same computer:
   `http://127.0.0.1:8777/...`). `NP_HOST=0.0.0.0` is what lets a TV or another device on your network open it;
   leave it out to keep it local.

**Keep it running** (pick one):

<details><summary>Docker Compose</summary>

```yaml
services:
  groupie:
    image: python:3.12-alpine
    restart: unless-stopped
    command: ["python3", "-u", "/app/companion/npserver.py"]
    volumes: ["./groupie:/app:ro"]      # the cloned repository
    ports: ["8777:8777"]
    environment:
      NP_HOST: 0.0.0.0
      MA_URL: http://192.168.1.20:8095
      MA_TOKEN: your_ma_token
      LB_USER: your_listenbrainz_user
      # HASS_URL: http://192.168.1.10:8123
      # HASS_TOKEN: your_ha_token
```

MPRIS (players on the same computer) does not work inside a container; Music Assistant, Home Assistant and
ListenBrainz do.
</details>

<details><summary>systemd (Linux)</summary>

`/etc/systemd/system/groupie.service`:

```ini
[Unit]
Description=groupie companion
After=network-online.target

[Service]
ExecStart=/usr/bin/python3 /home/YOU/groupie/companion/npserver.py
Environment=NP_HOST=0.0.0.0
Environment=MA_URL=http://192.168.1.20:8095
Environment=MA_TOKEN=your_ma_token
Environment=LB_USER=your_listenbrainz_user
Restart=always

[Install]
WantedBy=multi-user.target
```

Then `sudo systemctl enable --now groupie`. For MPRIS, run it as a user service (`systemctl --user`) instead, so it
sees your desktop session.
</details>

Tokens stay in the companion and are never sent to the browser. Check it works: `http://<computer-ip>:8777/np`
shows what it sees playing (`{"playing": false}` when nothing is).

## Configuration

Press **S** (or the gear in the top right, visible when the mouse moves).

![Settings](media/settings.jpg)

| Setting | What it does | Default |
|---|---|---|
| ListenBrainz user | where covers, play counts and (with the ListenBrainz source) the current song come from | — |
| Now playing source | **ListenBrainz** (works anywhere) or **local player** (companion: instant, with controls) | ListenBrainz |
| fanart.tv key | optional free key for HD artist photos | — |
| Now playing panel | auto-hide (on mouse move, track change and pause) or always visible | auto-hide |
| Language | English or Portuguese, for the interface and every fact (no mixing) | English |
| Brazilian artists in Portuguese | Brazilian artists get facts from Portuguese Wikipedia only, even with English chosen | on |
| Minimum photos | below this, the artist stays on the mosaic | 4 |
| Scene length | seconds per text scene | 15 |
| Mosaic swap speed | how often a tile changes: slow, normal, fast | normal |

`?user=` and `?source=` in the URL set the values once; a choice made in the panel wins and removes them from the URL.

| URL option | What it does |
|---|---|
| `?hud=always` | now playing panel always visible (screens without a mouse, like a TV) |
| `?lyrics=0` | no synced lyrics |
| `?lead=5` | show each lyric line 5 s early, for a screen that receives the page as a delayed video stream |
| `?rest=3` | after 3 minutes paused or with nothing playing, show photos and facts of the artists you play most; `?rest=0` starts at once (a music screensaver) |
| `?quick=1` | go straight to the artist photo, without the dive into the mosaic |
| `?lite=1` | light mode for weak devices (Fire TV, smart TV browsers): grayscale and duotone baked once on a canvas, no live CSS filters, blur or blend modes, no animated fades on mosaic tiles |

### Companion variables

Environment variables read when `npserver.py` starts (examples [above](#with-the-companion-instant-detection-and-player-controls)). All optional.

| Variable | Meaning | Default |
|---|---|---|
| `HASS_URL` | Home Assistant URL | — |
| `HASS_TOKEN` | Home Assistant long-lived token (never sent to the browser) | — |
| `MA_URL` / `MA_TOKEN` | Music Assistant server and long-lived token (never sent to the browser) | — |
| `HASS_PLAYERS` | only these Home Assistant `media_player`s, in this order (comma list); fetched one by one instead of the whole `/api/states` | all |
| `LB_USER` | ListenBrainz user for the last-resort `playing-now` | — |
| `FANART_KEY` | fanart.tv key handed to browsers that have none saved (`/cfg`), handy for kiosks | — |
| `NP_HOST` | address to listen on; `0.0.0.0` to serve a TV or another device on the network | 127.0.0.1 |
| `NP_PORT` | port | 8777 |
| `NP_ROOT` | folder with `index.html` | the repository root |

### Getting your music into ListenBrainz

- **Music Assistant:** add the built-in *ListenBrainz Scrobbler* plugin with your
  [user token](https://listenbrainz.org/settings/).
- **Spotify:** connect it at [listenbrainz.org/settings/music-services](https://listenbrainz.org/settings/music-services/details/)
  (ListenBrainz imports your plays; the current song may only show up with a delay).
- **YouTube Music, Jellyfin, Plex, Navidrome, Kodi and more:**
  [multi-scrobbler](https://github.com/FoxxMD/multi-scrobbler) or the integrations at
  [listenbrainz.org/add-data](https://listenbrainz.org/add-data/).
- **Browser players:** the [Web Scrobbler](https://github.com/web-scrobbler/web-scrobbler) extension.

## Usage

| Key | Action |
|---|---|
| **S** | settings |
| **F** | full screen |
| **M** | stay on the mosaic (toggle) |
| **Space** | play / pause *(local player source)* |
| **→ / ←** | next / previous track *(local player source)* |
| **Esc** | close settings |

![Now playing panel with controls](media/panel.jpg)

- **Pause** returns to the mosaic with the panel on screen; **play** dives in again.
- For a kiosk TV: `chromium --kiosk --app=http://.../?user=NAME`. The layout is designed at 1920×1080 and scales
  to any size; the scenes and the mosaic keep moving, which helps against burn-in.

## Limitations

- **ListenBrainz `playing-now` is only as fast as your scrobbler.** Music Assistant's plugin reports a song after
  30 seconds of playback (its progress event fires every 30 s), so with the ListenBrainz source the dive starts about
  30 s into the song. The local player source detects it in 1–2 s (Music Assistant through `MA_URL`/`MA_TOKEN`: at once).
- **Weak devices:** the full page needs a real GPU-accelerated browser. Fire TV sticks and smart TV browsers choke on
  it; use `?lite=1` there, and never inside an iframe (Fire OS's WebView froze in 12–18 s inside one, fine without),
  or render the page on a small PC and send it to the TV as video.
- Player controls exist only with the companion; ListenBrainz cannot control a player.
- Covers depend on the Cover Art Archive; releases without art leave a black tile.
- Facts are extracted automatically from Wikipedia; they are true to the article but not curated, and may touch
  personal topics.
- TheAudioDB is used with its public test key, which is rate limited; with the cache each artist is looked up about
  once a week.
- Last.fm and Spotify are not supported: this project uses free sources only, and Last.fm now requires a paid
  subscription for API keys.
- Tested on Chromium-based browsers on Linux, with Music Assistant and Home Assistant.

## Credits and trademark

Inspired by the **Now Playing** screen of the Microsoft **Zune** software and **Zune HD**, designed by the Zune team
at Microsoft. This is an independent fan project: it contains no Microsoft code, artwork, logos or fonts, and is
not affiliated with, sponsored or endorsed by Microsoft. Zune is a trademark of Microsoft Corporation.

Data from ListenBrainz and MusicBrainz (MetaBrainz Foundation), Cover Art Archive, Wikipedia and Wikidata
(Wikimedia Foundation), Wikimedia Commons, fanart.tv, TheAudioDB and LRCLIB. The lyrics layout follows [Phoenix](https://github.com/jswyhart/Phoenix) (MIT).

## Support

groupie is free and MIT-licensed, and always will be. If it made your TV a little more fun, you can buy me a coffee —
entirely optional, nothing is gated.

[![Ko-fi](https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/cascodigital)

## License

MIT — see [LICENSE](LICENSE). Album covers, artist photos and texts belong to their respective owners and are loaded
live from the services above; none are bundled in this repository except the screenshots and videos in `media/`.
