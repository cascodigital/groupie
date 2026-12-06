# groupie

Open `http://<your-home-assistant>:8777/?source=local` on the browser of the TV (or the PC connected to it), type your ListenBrainz user name in the settings panel and press **F** for full screen.

## Options

- **listenbrainz_user**: your ListenBrainz user name (covers, play counts, and last-resort "now playing").
- **music_assistant_url** / **music_assistant_token**: e.g. `http://homeassistant.local:8095` and a long-lived token from *Settings → Profile* in Music Assistant. Best source: any MA player, instant, plus the next track in the queue.
- **media_players**: Home Assistant `media_player` entities to follow, in order. Empty = all of them. No token needed, the add-on talks to Home Assistant directly.
- **fanart_key**: optional fanart.tv personal API key for more artist photos.
