# 🪦 Deleted projects log — history that carries on

**Dedicated folder for pack-deletion records only.** Nothing else goes in
here. When a Drive video pack is permanently deleted under the retention
rule (newest 20 packs kept; oldest 10 deleted at 15 GB — see `AGENTS.md`
§Drive retention and `docs/youtube-workflow/06-drive-and-git.md`), its
history must survive here so the next agent can carry on without it.

## Hard sequence (no exceptions)

1. Agent lists the candidate oldest-10 packs in chat; **creator confirms**.
2. Agent writes one `<pack-slug>.md` file per pack in this folder (below).
3. Agent **commits and pushes** the log files (current branch).
4. **Only then** permanently delete the Drive packs (trash + purge —
   trash still consumes the 15 GB quota).
5. Verify the pack count and record it in the doc-08 handoff values.

A pack with no log file in this folder must never be deleted. The same
rule applies to one-off deletions (e.g. `CoderAnimeMe - API TEST`).

## File format — `docs/project-log/<pack-slug>.md`

One file per deleted pack, named after the pack (e.g. `video-003.md`,
`video-004s-lotus-short.md`). Copy this skeleton and fill every field:

```markdown
# Deleted: <exact Drive pack folder name>

- **Video IDs:** video-XXX (+ video-XXXs Short)
- **Titles:** <exact published titles>
- **Published:** <dates> · YouTube: <long ID/URL> · Short: <ID/URL or —>
- **Site files kept in Git:** assets/data/videos/video-XXX.json, assets/code/video/video-XXX/<files>, assets/images/videos/video-XXX/<thumbnail>
- **Drive pack:** <folder name> (ID <id>), ≈<size>, created <date>
- **Contents at deletion:** <e.g. 2 final MP4s (sizes), recordings, voice lines, captions.srt, upload-package notes, thumbnail candidates>
- **Why deleted:** retention — pack count exceeded 20 (oldest-10 batch), batch date <date>
- **Confirmed by creator:** <date, in chat>
- **Log committed before deletion:** <commit date>
- **Deleted:** <date> (permanent, after trash)
- **Lesson carried forward:** <one line — what the next agent must remember>
```

## Index

| Pack log | Deleted | Reason |
|---|---|---|
| *(none yet — 8 packs exist, limit 20, nothing deleted as of 27 Dec 2026)* | | |
