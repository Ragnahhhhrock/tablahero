# Suno prompts: one backing track per rhythm stage

Every stage except Maqsum uses the built-in synth backing for now. To swap in a real track, generate it with the prompt below, drop the mp3 in `public/` and set `track` on the stage in `STAGES` (Claude will beat-map it).

Rules for every track: **instrumental, no vocals, no lead darbuka/tabla** (the player is the drummer), steady tempo, 4 bars of intro, about 60 to 75 seconds.

| Stage | Rhythm | BPM | Prompt |
|---|---|---|---|
| 1 | Maqsum | 100 | *(done: track.mp3)* |
| 2 | Baladi | 96 | Egyptian baladi instrumental, 96 BPM, Maqam Rast, oud and accordion lead, earthy bass on beats 1 and 2, light riq, warm street-café feel, no vocals, no solo drum, 4-bar intro |
| 3 | Saidi | 104 | Upper-Egyptian saidi instrumental, 104 BPM, Maqam Kurd, mizmar and rababa lead, heavy bass on the double doum, stick-dance energy, no vocals, no solo drum, 4-bar intro |
| 4 | Wahda | 92 | Slow Arabic wahda instrumental, 92 BPM, Maqam Nahawand, nay and qanun lead with string pad, spacious and romantic, no vocals, no solo drum, 4-bar intro |
| 5 | Malfuf | 100 | Fast Arabic malfuf instrumental, 100 BPM in 2/4 feel, Maqam Nikriz, qanun runs and violin section, driving 3-3-2 bass, entrance-music energy, no vocals, no solo drum, 4-bar intro |
| 6 | Ayoub | 100 | Trance-like Arabic ayoub instrumental, 100 BPM, Maqam Saba, hypnotic oud ostinato, frame-drum pulse, zaar ceremony mood, no vocals, no solo drum, 4-bar intro |
| 7 | Fallahi | 108 | Lively Egyptian fallahi instrumental, 108 BPM in 2/4 feel, Maqam Hijaz, mizmar and accordion lead, folk village party, no vocals, no solo drum, 4-bar intro |

All seven rhythms are traditional patterns in the public domain. Suno tracks follow Suno's licence for your plan.
