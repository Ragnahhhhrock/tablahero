# Tabla Hero

[![Part of 30 Products 30 Days](https://tablahero.com/badge.svg)](https://30products30days.com)

Mobile-first rhythm game for the tabla (darbuka), the Arabic goblet drum. Play at https://tablahero.com. The game is a single file, `public/index.html`, with no build step.

- One screen, one button: **PLAY**. No settings.
- Three pads: **Ka** (left), **Doum** (centre), **Tek** (right). Multi-touch, haptics, keyboard (←/Z, Space/X, →/C).
- Seven rhythm stages. Maqsum plays `track-maqsum.mp3` ("بطل الطبلة") , Baladi plays `track-baladi.mp3` ("دوم تك") and Saidi plays `track-saidi.mp3` ("ليلة فرح والدنيا"), both Suno vocal songs beat-mapped with a cubic tempo fit (`TRACKS` in index.html); other stages use synth backing.
- Adaptive difficulty: every run starts on **Easy**. At each 4-bar phrase, accuracy ≥ 80% over the last 12 notes levels up (Easy → Normal → Hard → Master); under 45% eases off.
- Judgement: Perfect ±45 ms, Great ±90 ms, Good ±140 ms, combo multiplier up to ×4, grade S–D, best score saved locally.
- 3D darbuka in the pad area: left rim = Ka, centre = Doum, right rim = Tek. Animated guide hands show where and when to strike each upcoming note, and mirror the player's taps.
- Bonus moves: **finger roll** (a ROLL bar on the last beat of a phrase once past Easy; tap fast, 5+ taps = +500, 3+ = +200, +20 per tap) and **sweep** ("CIRCLE THE DRUM" band on the back half of each phrase's 3rd bar; trace around the drum head: half circle +400, full circle +1000). Bonus points use the combo multiplier.
- Belly dancer silhouettes dance to the beat; more join at 8, 20 and 35 combo and leave on a miss.

Backing-track generator prompt: [BACKING-TRACK-PROMPT.md](BACKING-TRACK-PROMPT.md).

## Also on the home screen
- Silent animated tutorial loop (Doum, Tek, Ka, Maqsum, finger roll, sweep) behind the menu.
- Pause (❚❚ or Esc): resume, restart, quit to menu. Leaving the tab pauses.
- High scores: worldwide table on tablahero.com (D1), local top 10 elsewhere. English / العربية toggle (RTL, Cairo font).
- 30 Products 30 Days badge and a "Buy me a qahwa · $5" Stripe link.

## Layout
- `public/` static assets served by the Worker (`index.html`, `track-*.mp3`, `badge.svg`, `404.html`)
- `src/worker.js` Worker: `/api/session`, `/api/scores` (D1 `darbukahero-scores`), www → apex redirect
- `wrangler.jsonc` Worker config with custom domains `tablahero.com` and `www.tablahero.com`
- `designs/` design direction previews

## Deploy
`npx wrangler deploy` from the repo root (or connect the repo in Cloudflare → Workers & Pages → tablahero → Settings → Builds so every push to `main` deploys). The custom-domain routes create the DNS records for tablahero.com and www automatically.
