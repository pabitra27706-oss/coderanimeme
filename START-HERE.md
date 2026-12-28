# ▶️ Start here — paste this into any new chat

Copy everything in the box below as your first message in a new chat
(this repo open/connected). The agent then reads the full rule set itself.

```text
Read steps.md fully first, then AGENTS.md and
docs/youtube-workflow/08-agent-handoff.md, plus agent-note.txt at the root of
the newest approved Drive pack. Before any video work: run
python3 tools/check_boundary.py and do the AGENTS preflight (incl. Drive pack
count ≤ 20) + mandatory previous-pack check (newest packs root + subfolders;
copy newest pack + final edit pattern exactly). GitHub holds website files
only — audio, notes, video and captions stay in Drive.
Next video reference/topic (optional one line, blank = you pick): ___
MINIMUM-CREATOR RULE: I do only 2 things — (1) type/record the 2 takes you
prepare (landscape LONG code + portrait SHORT code, complete files), (2)
validate finals in Drive after the edit. Ask me for nothing else: no
concept/script/title/voice/thumbnail approvals, no auditions, no Drive-ID
hunting, no re-records for speed. When code is ready, send ONE short
recording request with instructions in 01_code; I upload to
02_recordings-from-you/ and reply "uploaded". Voiceover AUTO-SELECTS the
locked channel voice. Every final needs the complete code-writing segment
(my takes, speed fixed in edit, whole file on screen) before the payoff.
Only stop: finals in Drive — wait for my validation, then gate3Approved +
exact Termux commands. Never assume upload authorization.
```

## Agent — reading order (you were sent here; do all of it)

1. `AGENTS.md` — hard rules: GitHub↔Drive boundary, preflight, retention.
2. `docs/youtube-workflow/08-agent-handoff.md` — handoff values, exclusions,
   one-command pipeline template + creator verification checklist.
3. `steps.md` (repo root) — **the whole workflow in one
   file (read first)**: every step first-to-last, creator minimum jobs marked
   ⭐, and a reference to every other doc at its step. Then `skill.md` — the
   9-phase workflow (steps.md one-stop/minimum-creator rules override its old approval stops). **Simple creator-led
   path (read first): `docs/youtube-workflow/09-easy-future-video-workflow.md`**
   — creator does only 2 things: (1) type/record the 2 takes Arena prepares,
   (2) validate finals in Drive after the edit (the only stop); Arena picks/
   decides everything else itself and asks for nothing else, ending with
   ready-made Termux commands (plan first, then execute).
4. `docs/youtube-workflow/06-drive-and-git.md` — Drive layout, what may
   enter Git, 15 GB retention (newest 20 packs, oldest-10 deletion).
5. `docs/project-log/README.md` — if a deletion is due: log file first,
   commit + push, *then* delete. No log = no deletion.
6. `docs/content-ideas-reference.md` — future-proof library of 9 coding video
   pillars and 27 YouTube reference links beyond Python Turtle.
7. `docs/youtube-workflow/AGENT-TODO.md` — **1st action on every new video:**
   copy this file into the new Drive video pack root, tick `[x]` after every
   step, and run its Stop/Ask Check before ending any step.
6. `tools/youtube/README.md` §"Strict full pipeline" — before drafting or
   running any upload command (verify `tools/youtube/pipeline.py` exists in
   this checkout; older checkouts use the staged commands instead).
7. Run `python3 tools/check_boundary.py` and report the result before
   creating or committing anything.

## The whole system in 6 lines

- GitHub: only website-needed files (JSON-listed code + referenced thumbnail).
- Drive: everything else about a video — exchange only, no backups, 15 GB.
- Keep newest 20 packs; log to `docs/project-log/` before any deletion.
- Creator's only jobs: type the 2 recordings Arena prepares + watch finals in Drive and validate/approve exact files (only stop, never skippable). Everything else — concept/script/voice/thumbnail/pack — Arena decides and does, no other asks.
- Uploads start private; publish/captions/playlist need explicit approval.
- Secrets never in Git, Drive, or chat. Work only on the current branch.
