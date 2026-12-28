# ⚙️ Presets & Specs — CodeType, exports, audio, ffmpeg

## 1. CodeType Studio presets (creator Job-#1 takes — see `02-code-writer-verified.md`)

> **These presets are the default for every video:** they go into the `recording-instructions.md` Arena prepares for the creator's 2 Job-#1 takes (landscape complete LONG code + portrait complete SHORT code). The edit absorbs any speed miss — takes are accepted as-is, never re-recorded on demand.

| Setting | Shorts 9:16 ⭐ default | Long-form 16:9 |
|---|---|---|
| Ratio / Quality / Format | 9:16 · 1080p · **MP4** | 16:9 · 1080p · MP4 |
| Speed | **calculated ↓** (45–80 cps typical) | 40–60 cps |
| Humanize / Typos / Sound | ON / few / OFF if voiceover · ON if silent | ON / OFF / OFF |
| Font size | Large or X-Large (phones!) | Large |
| Theme / Cursor | Tokyo Night · Line | Tokyo Night · Line |
| Newline pause | 300 ms | 300 ms |
| End buffer | 2 s | 2 s |
| Watermark | `@coderanimeme`, bottom-right, 50 % | same |
| Minimap | OFF (clutter on phone) | ON ok |

### Speed formula (so typing lands exactly on the script)

```
typing_seconds = spoken_seconds − hook_seconds − payoff_seconds   (Shorts: ≈ total − 8s)
speed_cps      = total_code_chars ÷ typing_seconds
```
Examples: 717-char CSS at 40 cps ≈ 18 s · at 60 cps ≈ 12 s · 1,500-char Python
at 60 cps ≈ 25 s. CodeType shows *chars + estimated time* live — check it
matches before recording. High-speed jitter is auto-reduced ≥80 cps (app docs).

## 2. Export specs

| | Shorts | Long-form |
|---|---|---|
| Canvas | 1080×1920, 30 fps | 1920×1080, 30 fps |
| Codec | H.264 MP4, AAC 128 kbps+ | H.264 MP4, AAC 192 kbps |
| Length target | 25–45 s (≤60 s), loop-friendly | as short as the promise allows |
| Safe zone | keep text/code centre; avoid bottom ≈20 % & top ≈10 % (YouTube UI) | 5 % title-safe margins |
| Loudness | **−14 LUFS integrated, true-peak ≤ −1 dB** | same |
| Thumbnail | frame-1 is the cover; also 1280×720 still for channel page | 1280×720, ≤3–5 words |

## 3. Audio rules

- Voice first: the **locked channel voice `voice-06`** (male, creator-
  picked 28 Dec 2026) — same voice in every video, no auditions; chunks
  ≤1,500 chars per generation, split at sentence breaks.
- Typing sound: takes are recorded sound-off; if any typing audio is present, strip it (or duck **−15 to −20 dB**) under the voice.
- No clipping, no room echo; fade out last 0.3 s; end buffer 2 s hold.

## 4. ffmpeg recipes (run where ffmpeg exists — your PC / CI; see note in Phase 4b)

```bash
# Inspect a recording (duration / size / fps)
ffprobe -v error -show_entries format=duration -show_entries stream=width,height,rprocesscodec -of default=noprint_wrappers=1 02-typing.mp4

# Hook (result) + typing + payoff, voice on top, loudness-normalised
ffmpeg -i 01-output.mp4 -i 02-typing.mp4 -i voiceover.mp3 -filter_complex \
 "[0:v]trim=end=3,setpts=PTS-STARTPTS[v0];[1:v]setpts=PTS-STARTPTS[v1];\
  [0:v]trim=start=12,setpts=PTS-STARTPTS[v2];\
  [v0][v1][v2]concat=n=3:v=1:a=0,scale=1080:1920:force_original_aspect_ratio=decrease,\
pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v]" \
 -map "[v]" -map 2:a -c:v libx264 -pix_fmt yuv420p -c:a aac -b:a 160k \
 -af loudnorm=I=-14:TP=-1:LRA=11 -shortest final-1080p-9x16.mp4

# Extract frames for thumbnail choice (every 2 s)
ffmpeg -i final-1080p-9x16.mp4 -vf fps=1/2 frame-%02d.jpg

# Make a text-free "clean" thumbnail still from the result frame
ffmpeg -ss 2 -i 01-output.mp4 -frames:v 1 thumbnail-clean.jpg
```

> ⚠️ Honesty rule: if `ffmpeg` is absent (it was absent in the Arena sandbox
> on 26 Dec 2026 — `node v22.22.3`, `python3 3.11.2` present, ffmpeg not),
> Arena says so and either (a) uses CodeType's own MP4 + voice mux on your
> machine via `tools/video/`, or (b) installs ffmpeg first. Never fake a render.

## 5. Captions

Minimum: corrected script in the upload package (YouTube auto-captions +
viewer-visible). Better (phone-first): burn word-by-word captions in the
assembly step when time allows — many viewers watch muted; pattern interrupts
every ~5 s in Shorts / 15–20 s in long-form.
