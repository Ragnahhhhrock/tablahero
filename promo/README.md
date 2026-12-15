# Tabla Hero promo video

`tablahero-promo.mp4`: 31 s vertical (1080x1920, 30 fps) promo cut to the last 31 s of "بطل الطبلة" (track-maqsum.mp3).

How it's made (`tools/`):
1. `capture.js` plays the real game in headless Chromium on a virtual clock and screenshots every frame (menu, Arabic menu, Maqsum autoplay run + game over, Baladi, Saidi). It needs a copy of `public/` served on :8766 with internals exposed as `window.__g` (see the inject in the script notes).
2. `text.js` renders the super-text sprites with the game's fonts (Audiowide, Monoton, Cairo).
3. `compose.py` + `timeline.py` do the edit: cuts on the song's beat grid (TRACKS.maqsum.beatFit), zoom punches, shake, whip/zoom/spin/glitch transitions, flashes, rings, star bursts, speed lines, then mux the music with ffmpeg. Edit the shot list in `timeline.py` (times are in beats).
