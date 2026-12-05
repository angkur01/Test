# Editing Plan: Slime Mart Toy Haul (9:16 Vertical Short)

## Source Media Analysis (`ffprobe` + visual/audio review)
- **File:** `media_1796506426938_34e40bf1.mp4`
- **Resolution & Aspect:** `720x1280` (9:16 vertical)
- **Frame Rate & Duration:** `29.97 fps` (`2997/100`), `30.13s` video (`903` frames), `30.23s` HE-AAC stereo audio (`44100 Hz`)
- **Visual Observations:**
  - Baked-in center caption (`"I FINALLY found them!! 😍"`) runs across the middle of the frame.
  - Strong whip-pan blur intro (`0.00s–1.05s`) and whip-pan blur outro (`29.10s–30.10s`).
  - Static pauses and repetitive grabs between `1.05s–2.85s`, `7.80s–10.15s`, `12.10s–13.20s`, `15.65s–17.15s`, `18.85s–20.60s`, `22.85s–24.45s`, and `27.30s–29.10s`.
- **Audio Observations:**
  - Authentic reaction (`"Oh yeah!"` around `3.5s`), crisp plastic bag crinkles (`6.5s–22.5s`), plus background store PA radio DJ chatter (`-20` to `-25 dB` RMS).

---

## Cut List & Timeline (~16.9s Final Runtime)

| # | Segment | Source Range | Kept Dur | Purpose / Action | Motion & Transition |
|---|---------|-------------|----------|------------------|---------------------|
| 1 | **Hook Whip-In** | `0.00s – 1.05s` | `1.05s` | Fast motion-blur aisle reveal | Subtle zoom-in `1.00 → 1.06`; `smoothleft` (`0.18s`) |
| 2 | **Gasp & Reveal** | `2.85s – 5.55s` | `2.70s` | Steps back, `"Oh yeah!"`, hands on face | Smooth push-in `1.00 → 1.10` toward upper frame; `wipeup` (`0.16s`) |
| 3 | **First Grab** | `5.55s – 7.80s` | `2.25s` | Grabs first yellow Slime Mart pack | Dynamic zoom `1.02 → 1.09`; `smoothleft` (`0.16s`) |
| 4 | **High Shelf Raid** | `10.15s – 12.10s` | `1.95s` | Reaches high to pull down extra packs | Upward pan + zoom `1.04 → 1.11`; `dissolve` (`0.16s`) |
| 5 | **Mega Stack Hug** | `13.20s – 15.65s` | `2.45s` | Hugs huge stack of yellow bags | Gentle push-in `1.00 → 1.07`; `zoomin` (`0.18s`) |
| 6 | **Close-Up Reaction** | `17.15s – 18.85s` | `1.70s` | Excited lean-in to lens with packs | Smooth push-in `1.00 → 1.09`; `smoothright` (`0.16s`) |
| 7 | **Full Haul Reveal** | `20.60s – 22.85s` | `2.25s` | Shows full arms + Slime Mart basket | Smooth pull-back `1.10 → 1.00`; `smoothup` (`0.18s`) |
| 8 | **POV Victory Walk** | `24.45s – 27.30s` | `2.85s` | High-angle POV aisle walk with haul | Subtle drift zoom `1.00 → 1.06`; `dissolve` (`0.15s`) |
| 9 | **Loop Whip-Out** | `29.10s – 30.10s` | `1.00s` | Motion-blur whip-pan outro for seamless loop | Fast zoom-out `1.05 → 1.00` |

**Total removed:** ~13.2s of static pauses, camera adjustments, and repetitive pacing.

---

## Visual Effects, Grading & Framing (`1080x1920`, 9:16)
- **Upscaling & Crispness:** Lanczos upscale (`720x1280 → 1080x1920`) with light unsharp mask (`luma_amount=0.45`) so text and packaging pop cleanly.
- **Cinematic Color Grade:** Subtle brightness/contrast/saturation lift (`eq=contrast=1.06:brightness=0.015:saturation=1.14`) and gentle vignette (`vignette=PI/7`) to focus attention on the subject and bright yellow Slime Mart packaging.
- **Synchronized Animated Subtitles (ASS / `libass`):**
  - Positioned in the **lower safe zone** (`y ≈ 1500` on `1080x1920`) to stay completely clear of the baked-in center text (`"I FINALLY found them!! 😍"`) and social bottom UI.
  - Pop-in scale bounce animation (`\t(0,110,\fscx100\fscy100)`) + crisp dark pill/outline (`DejaVu Sans` Bold) synced to each beat (`"THE HUNT IS OVER!"`, `"OH YEAH!!"` synced to her vocal, `"FOUND SLIME MART!"`, `"GRABBING THEM ALL"`, `"SO MANY PACKS!!"`, `"LOOK AT THIS HAUL!"`, `"ARMS COMPLETELY FULL"`, `"HURRY & GET YOURS!"`).

---

## Audio Design
- **Natural Audio Preservation & Cleanup:**
  - High-pass filter at `90 Hz` + gentle presence boost around `2.5 kHz` + `loudnorm` so her `"Oh yeah!"` reaction and crisp bag crinkles cut through cleanly while taming low rumble.
  - Volume automation / ducking so natural reaction moments (`"Oh yeah!"` and bag crinkles) stay prominent while store PA radio chatter sits softly underneath.
- **Music Bed:**
  - No external licensed music tracks exist in the workspace, so an original, royalty-free upbeat pop/marimba instrumental backing track (`bgm.wav`, 116 BPM in C major: warm Rhodes chords, bright pluck melody, soft bass, crisp groove) is synthesized cleanly and mixed at `-16 dB` under the natural audio with smooth fade-in/fade-out and final `-14 LUFS` EBU R128 loudness normalization.

---

## Output & QA
- **Target File:** `output/slime_mart_final_9x16.mp4`
- **Codec Specs:** `1080x1920`, `29.97 fps` (`30000/1001`), H.264 High (`yuv420p`, CRF 17, preset `slow`), AAC Stereo `44100 Hz` `192 kbps`, `+faststart`.
- **Verification:** `ffprobe` stream validation, `ffmpeg -v error` decode check, visual contact sheet + `read_file` inspection, and audio playback inspection.
