# 🎬 CoderAnimeMe — You & Arena Build Beautiful YouTube Videos Together

> **One workflow, every video.** You record. Arena plans, codes, voices, edits,
> thumbnails, and publishes the metadata. Nothing is uploaded to YouTube without
> your approval of the finals in Drive (the one stop).
>
> Created: **26 December 2026** · Branch: `arena/af90f38f-coderanimeme`

## The team

| Who | Does what |
|---|---|
| **You (creator)** | Drop a reference or name a topic → (optional) upload any existing recording → watch finals in Drive + approve (the only stop) → run the Termux commands → publish-day taps → paste back the YouTube link |
| **Arena (assistant)** | Research + script → write the code/demo → Drive folder + files → locked-voice (`voice-06`) narration → output-only merge/edit → frames + thumbnail (**Arena picks**) → title/description/tags → Git/site update |

## Pick your path

| File | Read it when |
|---|---|
| [steps.md](../../steps.md) | **⭐ START HERE — the ENTIRE workflow in ONE file**: what to read before starting, every step first-to-last (idea → audit), your minimum jobs marked ⭐, exact Termux commands, and a reference to every other doc at its step |
| [09-easy-future-video-workflow.md](09-easy-future-video-workflow.md) | **Easy path for every future video — read this first**: you only drop a reference (+ optional existing recording) + watch finals in Drive (the only stop); Arena suggests OR copies frame-by-frame, builds everything, ends with one Termux pipeline command |
| [03-step-by-step.md](03-step-by-step.md) | **Every video** — the 9-phase workflow with exactly who does each step |
| [04-templates.md](04-templates.md) | Starting a video — brief, script, shot-list, thumbnail & upload-package templates (copy-paste) |
| [05-presets-and-specs.md](05-presets-and-specs.md) | Recording/editing — CodeType Studio settings, sizes, ffmpeg commands, audio rules |
| [06-drive-and-git.md](06-drive-and-git.md) | Organising files — Drive folder layout, naming, Git/site update rules, `.gitignore` |
| [08-agent-handoff.md](08-agent-handoff.md) | **Persistent agent handoff** — reusable workflow, completed-package exclusions, and approval/safety gates for a next agent |
| [checklist.md](checklist.md) | Per-video tick-list (copy into the Drive folder) |
| [01-research-2026.md](01-research-2026.md) | Why the workflow is shaped this way (2025–2026 YouTube research, with sources) |
| [02-code-writer-verified.md](02-code-writer-verified.md) | Proof Code-writer / CodeType Studio is fixed & live (checked 26 Dec 2026) |
| [WORKLOG-2026-12-26.md](WORKLOG-2026-12-26.md) | **Everything Arena did today**, in order — what was checked, written, and what is still yours to do |
| [WORKLOG-2026-12-28.md](WORKLOG-2026-12-28.md) | **28 Dec 2026**: Video-008 uploaded + scheduled, automation round 2 (manifest self-fetch, live progress UI), one-token login, cleanup script, 3-second experiment (built, uploaded twice privately, deleted), docs refresh — and what is still yours |
| [../youtube-upload-automation/README.md](../youtube-upload-automation/README.md) | **Upload automation and Drive validation (27 Dec 2026)** — staged private-upload tools, offline tests, Google Cloud/OAuth setup, quotas, and Drive download + zero-call validation. Live finishing and publishing remain separate stages |
| [SCHEDULED-UPLOADS-005-007.md](SCHEDULED-UPLOADS-005-007.md) | **Scheduled-upload plan for Videos 005–007 (7 uploads, 27–29 Dec 2026 IST, long+Shorts together)** — researched posting times + links to each video's copy-paste scheduled pack (titles/descriptions/tags/captions/thumbnails) + **008 addendum: uploaded + scheduled Wed 30 Dec 2026 via pipeline** |
| [07-future-video-pack-playbook.md](07-future-video-pack-playbook.md) | **Playbook for every next video** — exact files/templates to create (brief, code, voice, captions, descriptions, scheduled pack, site entries), attached-Related-Video rule, code-link blank→site-page rule, AAC audio check, QA gates |

## The one stop (you stay in control)

1. **Script, voice, thumbnail** — Arena decides (locked channel voice `voice-06`; Arena picks the thumbnail) and keeps going. *No approvals, no waiting.*
2. **Final approval (the only stop)** — Arena puts the finished videos in Drive; you watch them and approve the exact files. *Only then does any upload command exist.*

(Full rule: [`steps.md`](../../steps.md) Part 2.)

## Default format (matches your working Video-003)

- **YouTube Shorts, 9:16, 1080×1920, 25–45 seconds** — result first, code typing, voiceover, loop ending.
- Long-form (16:9) only when a topic is too deep for a Short; its best moments are then atomised back into Shorts (see research).
- **Tools:** [CodeType Studio](https://pabitra27706-oss.github.io/Code-writer/) only if a typing version is explicitly requested · your screen recording only if you offer one · locked Arena voiceover (`voice-06`) + Arena-picked thumbnail · Drive to exchange · GitHub (this repo) for the website.

## Start the next video (one sentence is enough)

Say e.g. *"Make Video-005: Recursive Geometry"* and Arena
runs brief + script + code + Drive folder and keeps going — the only stop is after finals are in Drive (steps.md one-stop rule).

Video-004 (Lotus) is complete and published (long + Short, 26 Dec 2026).
A ready-made folder still exists in Drive: `CoderAnimeMe - Video-005 - Recursive Geometry`
(empty — see WORKLOG). Its slug only promises a topic; Arena finalizes the title itself before recording.
