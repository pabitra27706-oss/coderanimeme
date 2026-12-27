# Video-005 — Edit notes (Gate 2 drafts built 26–27 Dec 2026)

Status: **Gate 2 drafts complete — thumbnail FINAL chosen 27 Dec 2026 (see Thumbnails). Ready for creator upload.**

## Long-form draft
`Video-005_Long_draft_1080p.mp4` — 1920×1080 · 30 fps · **2:56.5** · voice −14 LUFS (measured input −19.40, linear loudnorm)
Drive: `03_exports/` (id `12_dqcMRhhaOGWj8eEVK4rK8Nq8zTyRZ9`)

Actual chapters (burned labels match):
| Time | Chapter |
|---|---|
| 00:00 | The finished tree (hook, slow zoom + falling petals) |
| 00:17 | 1 - Imports, colours and helpers |
| 00:46 | 2 - One branch - forward and colour (canopy close-up interrupt 00:46–00:48) |
| 01:11 | 3 - Recursion - branch calls itself (close-up interrupt 01:11–01:13) |
| 01:40 | 4 - Motion - falling petals |
| 02:03 | 5 - main setup - and bloom (output payoff from ~02:13) |
| 02:23 | Four seasons: spring 02:23 · autumn 02:28 · winter 02:33 · neon 02:38 |
| 02:43 | Payoff + "Code. Create. Grow." end text |

- Voice: `voice-01` — creator rejected the first audition pair ("both are bad"), selected from the second pair. Chunks L1–L7 in `voice/`, script in `voice-script-final.md` (narration reordered to typing/file order).
- Typing: creator's `cherry_tree_1080p_landscape-16-9.mp4` (2:11.4) segmented by code position and retimed to narration; typing sound stripped (export was silent).
- Output: Arena-generated mock-turtle replay clips (`output-spring-1080p.mp4` + seasons) — no Pydroid recording (creator decision).
- Captions: burned ASS from `captions.srt` (51 events, sentence-proportional timing) + saturation/contrast grade, fades in/out.
- Build method: segment-wise encodes + final concat (single-pass mega-graph stalled twice; segment-wise was reliable). ffmpeg via `imageio-ffmpeg` static binary (sandbox has no system ffmpeg).

## Shorts (finished 27 Dec, fast ultrafast pass)
- **005S-A** `Video-005S-A_TreeGrow_1080p.mp4` — 1080×1920 · **27.0 s** · Drive `03_exports/` (`14An_THOQya8eN0Vn0vKiHQA0A9M9mHlu`)
  Hook poster (zoom) → portrait typing (sped to voice) → poster payoff (loop). Voice SA (loudnorm in −19.68). QA frame checked: captions readable.
- **005S-B** `Video-005S-B_Seasons_1080p.mp4` — 1080×1920 · **28.1 s** · Drive `03_exports/` (`1--WeYG517BtwAWnazen1b8qA2Z42JHDz`)
  First SB voice drifted ~2 s against season visuals (caught in QA frame), so voice was regenerated (SB2, `voice/SB2.mp3`) with equal-length season lines and visuals rebuilt on exact sentence windows: spring 0:00–0:08 · autumn 0:08–0:12 · winter 0:12–0:16 · neon 0:16–0:20 · payoff →0:28. QA frame verified aligned. Loudnorm in −19.47.

## Thumbnails (FINAL — chosen 27 Dec 2026)
✅ **Chosen: A — "IT GROWS ITSELF"** → copied to `thumbnail-final.jpg` (Short thumbs: A → `thumbnail-short-a.jpg` for 005sa, B → `thumbnail-short-b.jpg` for 005sb).
`assets/images/videos/video-005/thumbnail-candidate-a.jpg` ("IT GROWS ITSELF") and
`thumbnail-candidate-b.jpg` ("1 FUNCTION → 1 TREE"), from the real output frame.
Contact sheet presented to creator 26 Dec; also `thumbnail-contact-sheet.png` in this folder.

## Publish order (when creator approves — Gate 3)
1. Long video first (upload package in `04_upload-package/` next), tick AI-voice disclosure.
2. Shorts after; set the long video as each Short's related video.
3. Phase 7: site entries pre-created on the branch (`video-005.json`, `video-005sa.json`, `video-005sb.json`) — fill in live URLs when sent back.
