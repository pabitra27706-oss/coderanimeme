# ▶️ Start here — paste this into any new chat

Copy everything in the box below as your first message in a new chat
(this repo open/connected). The agent then reads the full rule set itself.

```text
Read AGENTS.md fully, then follow docs/youtube-workflow/08-agent-handoff.md.
Before any video work: run python3 tools/check_boundary.py and do the AGENTS
preflight (incl. Drive pack count ≤ 20). Also read
docs/youtube-workflow/00-FULL-WORKFLOW.md (the whole workflow in one file),
skill.md,
docs/youtube-workflow/06-drive-and-git.md, and tools/youtube/README.md
(pipeline section). GitHub holds website files only — all audio, notes,
video and captions stay in Drive. Ask me for the exact Drive pack and Gate
approvals; never assume them. Give me the zero-call plan command first —
never an execute command until I confirm the plan.
```

## Agent — reading order (you were sent here; do all of it)

1. `AGENTS.md` — hard rules: GitHub↔Drive boundary, preflight, retention.
2. `docs/youtube-workflow/08-agent-handoff.md` — handoff values, exclusions,
   one-command pipeline template + creator verification checklist.
3. `docs/youtube-workflow/00-FULL-WORKFLOW.md` — **the whole workflow in one
   file (read first)**: every step first-to-last, creator minimum jobs marked
   ⭐, and a reference to every other doc at its step. Then `skill.md` — the
   9-phase workflow and the 3 gates. **Simple creator-led
   path (read first): `docs/youtube-workflow/09-easy-future-video-workflow.md`**
   — creator only picks/drops a reference + records typing + Gate-3 watch;
   Arena suggests or copies frame-by-frame and builds the rest, ending with
   the single Termux pipeline command (plan first, then execute).
4. `docs/youtube-workflow/06-drive-and-git.md` — Drive layout, what may
   enter Git, 15 GB retention (newest 20 packs, oldest-10 deletion).
5. `docs/project-log/README.md` — if a deletion is due: log file first,
   commit + push, *then* delete. No log = no deletion.
6. `tools/youtube/README.md` §"Strict full pipeline" — before drafting or
   running any upload command (verify `tools/youtube/pipeline.py` exists in
   this checkout; older checkouts use the staged commands instead).
7. Run `python3 tools/check_boundary.py` and report the result before
   creating or committing anything.

## The whole system in 6 lines

- GitHub: only website-needed files (JSON-listed code + referenced thumbnail).
- Drive: everything else about a video — exchange only, no backups, 15 GB.
- Keep newest 20 packs; log to `docs/project-log/` before any deletion.
- Creator approves 3 gates; Gate 3 (watch final MP4) is never skippable.
- Uploads start private; publish/captions/playlist need explicit approval.
- Secrets never in Git, Drive, or chat. Work only on the current branch.
