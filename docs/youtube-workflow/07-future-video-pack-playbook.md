# 07 — Future Video Pack Playbook (how to create each next video's files)

> **Use this for every new video (Video-008 onwards).** It defines exactly which files to
> create, where they live, and the wording/formatting rules learned from Videos 005–007 —
> so each new pack is copy-paste ready for a scheduled upload with no fixes afterward.
> Pairs with: [03-step-by-step.md](03-step-by-step.md) (Phases — one-stop rule in `steps.md`) ·
> [04-templates.md](04-templates.md) · [05-presets-and-specs.md](05-presets-and-specs.md) ·
> [checklist.md](checklist.md) · [SCHEDULED-UPLOADS-005-007.md](SCHEDULED-UPLOADS-005-007.md) (worked schedule example).
>
> Created 27 Dec 2026. Channel defaults: **CoderAnimeMe** · channel link
> `https://youtube.com/@coderanimeme` · AI voice **locked channel voice `voice-06`** (male — every video) · loudnorm −14 LUFS ·
> Category **Education (27)** · Audience **Not made for kids** · Language **English** ·
> Licence **Standard YouTube licence** · AI/altered disclosure **Yes** (AI voiceover, creator confirms at the finals stop).

---

## 0. Golden rules (the corrections baked in)

1. **Long + Short(s) publish together on one pair-day, India time (IST).** Default pattern:
   Long **5:30 PM IST** → Short(s) **6:30 PM IST** (second Short 7:30 PM). Prefer a Friday
   pair-day when free (best Shorts day); weekend-morning long (10:00 AM IST) is the alternate
   long slot. Never same-minute long+Short — the gap lets processing finish and lets the
   creator attach the Related Video the same day.
2. **Shorts reference the long ONLY via the attached Related Video.** Short descriptions say,
   verbatim: `Full tutorial + code: see the relevant video attached to this Short 👆`
   **Never** write a "paste the long link here" placeholder/instruction — the long's URL does
   not exist while scheduling, and the Related Video attachment is the clickable route anyway.
   Release-day job: Studio → Short → Edit → **Related video** = that pair's long → Save.
3. **Code link starts EMPTY (or channel link), becomes the site page at Phase 7.** While a
   video is being prepared, the description's code-link line is left blank:
   `💻 FULL CODE (filename.py) — copy it, run it, remix it:` followed by an **empty line**.
   Only if text must go live before Phase 7, use the channel link
   `https://youtube.com/@coderanimeme` there instead. At Phase 7, when the site entry exists,
   the link is `https://pabitra27706-oss.github.io/coderanimeme/video.html?id=video-00X`
   (already-filled links in Videos 005–007 follow this final form). **Never** use a GitHub
   `blob/...` raw-code link in a public description — the site page (highlighted + copy/download) is the public face.
4. **No full code dump in descriptions.** Target ≈1,200–1,800 characters, hard limit 5,000.
   Formula in §4. (Video-007's first package broke this — do not repeat.)
5. **Chapters come from the FINAL edit timeline** (`edit-notes.md`), never a tentative early list. Description chapters must match the burned chapter pills second-for-second.
6. **Finals must carry AAC audio.** Check every exported MP4's streams before the finals stop
   (Video-006 lesson: PCM-in-MP4 plays silent on phones). Encode audio as AAC LC, 48 kHz;
   verify with a volume check (voice max ≈ −1 dB after loudnorm −14 LUFS).
7. **Narration order = code/output order.** Voice script follows the code top-to-bottom;
   chapters follow the same order.
8. **One stop only:** Arena decides concept/script, thumbnail winner, and
   voice (always locked `voice-06`) without waiting. The creator's only
   approval is watching the actual final files in Drive (the finals stop),
   where disclosure/audience answers recorded in the pack are confirmed.
9. **Voiceover auto-selects; code-writing is compulsory (28 Dec 2026).**
   Narration always uses the locked channel voice automatically — no
   audition, no approval ask. Every final (Long + Short) MUST include a
   code-writing/typing segment showing the shipped code being written,
   then the output payoff: use any creator typing clip in Drive as-is
   (speed fixed in the edit, never a re-record demand), otherwise Arena
   renders the typing animation from the shipped code itself. The
   creator's last step remains the finals review/approval (Gate 3).

## 1. Folder & file map (create all of these per video)

### In this repo

```
assets/code/video/video-00X/
├─ brief-and-script.md                 # Phase 0–2: concept, titles, script, chapters (tentative)
├─ <topic>.py                          # long-form teaching code (commented)
├─ recording-instructions.md           # Phase 3: code-writing segment plan (compulsory) + settings if creator offers a clip
├─ voice-script-final.md               # locked-voice (`voice-06`) narration (code/output order) + chunk durations
├─ voice/L1.mp3 … L7.mp3, S.mp3        # voice-06 chunks (Short: S, or SA/SB if two Shorts)
├─ captions.srt                        # long-form timed captions (also burned in)
├─ edit-notes.md                       # final timeline/chapters, durations, Drive IDs, QA notes
├─ upload-package-descriptions-captions.md   # Phase 5 copy-paste pack (template §5)
├─ scheduled-upload-pack.md            # Phase 5+ schedule header + verbatim package + SRT appendix (template §6)
├─ thumbnail-contact-sheet.png         # A/B candidates side-by-side (Arena picks the winner)
├─ <long-output/poster/preview files>  # Arena-rendered outputs (MP4s are gitignored — Drive holds masters)
└─ short/
   ├─ <topic>-short.py                 # comment-free Short cut (same drawing/numbers)
   └─ GUIDE.md                         # remix table for learners (numbers they can change)

assets/images/videos/video-00X/
├─ thumbnail-candidate-a.jpg           # ≤5 words, phone-readable, from a REAL output/poster frame
├─ thumbnail-candidate-b.jpg
└─ thumbnail-final.jpg                 # created at Phase 7 = Arena-picked winner (site + upload reference)

assets/data/videos/video-00X.json      # Phase 7 only (after publish) — see §8
assets/data/videos/video-00Xs.json     # Phase 7 Short entry
```

### In Drive (pack root `CoderAnimeMe - Video-00X - <Topic>`)

```
01_code/                 code files, GUIDE, brief
02_recordings-from-you/  creator typing clip if present (used as-is, speed fixed in edit); otherwise empty — Arena renders typing
03_exports/              final MP4s (Long + Short(s)) · upload-package MD · scheduled-upload-pack.md
04_upload-package/       thumbnail candidates A/B (+ final), captions.srt copies
short/ (if used)         Short code/guide duplicates
```

Record every Drive file ID in `edit-notes.md` (finals, thumbnails, packs) — the scheduled
pack's Drive links come from there.

## 2. Phase 1–2 files: `brief-and-script.md` + code

`brief-and-script.md` sections (copy Video-006/007 structure):

- Status line: format (1 Long + 1 Short barbell default) + finals-approval = pending
- Concept: one-line promise; working + alt titles; Short title
- How it works in **code/output order** (this becomes chapters + voiceover order)
- Honest source note (if a reference clip/file inspired it: what was verified, what was re-derived — never publish reference media)
- Files taught + Arena-rendered outputs to make
- Format/specs; tentative chapters; retention re-hooks
- Voiceover script draft (finalised by Arena; locked voice `voice-06`) + Short script (~30 s, sentence-split = burned caption lines)
- Recording note → `recording-instructions.md` (code-writing segment is compulsory: creator clip if in Drive, else Arena-rendered typing from shipped code)
- Thumbnail brief (base frame, A/B text ≤5 words) and upload sketch (title/tags/pinned draft)

Code rules:

- Long file: commented teaching version; Short file: same drawing/numbers, comments stripped.
- **Mock-verify before rendering** (bounds/closure checks with a harness) — the shipped
  code must provably draw the shipped output.
- Note char/line counts in the brief (typing-speed planning for the compulsory code-writing segment — presets doc 05 formula).

## 3. Phase 3–4 files: recordings, voice, captions, edit-notes, thumbnails

- **Code-writing segment (compulsory):** every final shows the shipped code
  being written before the payoff. Use any creator typing clip in Drive
  as-is (speed fixed in the edit; never demand a re-record), otherwise
  Arena renders the typing animation from the shipped code's exact lines.
  `recording-instructions.md` (preset doc 05 settings) only when the
  creator offers a clip. Voiceover auto-selects the locked channel voice.
- **`voice-script-final.md`:** final narration in code/output order with locked
  voice `voice-06`, chunked L1–Ln (+ S/SA/SB), measured durations listed.
  No approval stop before voiceover — Arena proceeds (one-stop rule).
- **`captions.srt`:** sentence-proportional cues matching burned captions; this file is
  also the optional YouTube subtitle upload (Studio → Subtitles). Shorts: captions burned in;
  list the burned lines in the upload package (§5).
- **`edit-notes.md`:** final timeline table (**actual chapter timestamps**), segment sources,
  voice/loudnorm measurement, Drive IDs for every export, QA frame checks (hook/output/payoff),
  **audio-stream check result (AAC ✓ + volume numbers)**, thumbnail A/B status, publish order.
- **Thumbnails:** 2 candidates from a real frame, big ≤5-word text, phone-readable;
  contact sheet PNG in the pack folder; **Arena picks the winner itself** (no A/B stop).
  Winner is later copied to `thumbnail-final.jpg` — never overwrite candidates.

**Pre-stop QA (before finals go to Drive):** extract hook/output/payoff frames (captions clear
of poster text, chapter pills correct) · probe streams (H.264 + **AAC audio**, durations,
volumedetect max ≈ −1 dB) · watch-check Short loop (last frame = first frame) ·
thumbnails checked by Arena.

## 4. Description formula (long-form) — copy this shape every time

```
<Hook line 1 — finished result was NOT drawn by hand, it GREW/was coded + emoji>
<Hook line 2 — one-sentence promise: the one function/idea + payoff. No images, just Python Turtle.>

In this beginner-friendly Python Turtle tutorial you will learn:
• <skill 1 — the core trick with exact numbers>
• <skill 2 — the reusable pattern>
• <skill 3 — background/animation ingredient>
• <skill 4 — polish move (tracer/update/seed…)>

⏱ CHAPTERS
00:00 <hook chapter>
00:XX 1 - <section 1>
… (FINAL timestamps from edit-notes.md, same words as burned pills)

💻 FULL CODE (<filename>.py) — copy it, run it, remix it:
<blank while preparing → channel link only if publishing before Phase 7 → video.html?id=video-00X at/after Phase 7>

🧪 TRY IT YOURSELF
• <remix 1>
• <remix 2>
• <remix 3>

🌿 New coding art every week — subscribe and code with me!
Code. Create. Grow. 🚀

#python #coding #programming #learnpython #pythonturtle #creativecoding #generativeart #beginnerfriendly #coderanimeme
```

Rules: title ≤100 chars, no `<`/`>` (add 1–2 alternates in the package, pick one);
hashtags line last; **never paste the code itself** (site link only); count characters (<5,000 hard, ~1,500 target).

**Short description shape:**

```
<Hook: result + the trick in one line + emoji>
<Second line: the how in one breath>

Full tutorial + code: see the relevant video attached to this Short 👆

<Remix CTA one line>
Code. Create. Grow. 🚀

#shorts #python #coding #programming #pythonturtle #learnpython #creativecoding #coderanimeme
```

**Tags:** one comma-separated line in a code block (7–12 tags: topic + `python turtle` +
`python tutorial for beginners` + `creative coding` + `coderanimeme`…). Short tags likewise.

**Pinned comment:** one question/prompt tied to the remix ("what will YOUR … say?") + pointer
to code/long video. Post + pin manually after publishing (API cannot pin).

## 5. `upload-package-descriptions-captions.md` — TEMPLATE (Phase 5)

```markdown
# Video-00X — Upload Package: Titles, Descriptions, Captions & Tags <emoji>

> **Copy-paste ready.** Publish order: **long first → Short(s)**, set the long as each Short's
> Related Video on release day (Short descriptions already point to "the relevant video attached").
> ⚠️ Tick YouTube's **AI / altered content disclosure** (AI voiceover) on every upload.

## 📁 Files in this package (Drive `03_exports/`)
| # | Film | File | Length | Spec |
| 1 | Long-form | `Video-00X_Long_<Topic>_1080p.mp4` | M:SS | 1920×1080 · 30 fps · AAC audio |
| 2 | Short | `Video-00XS_<Topic>_1080p.mp4` | N s | 1080×1920 · AAC audio |
Drive long: <link> · Drive Short: <link>

# 1️⃣ LONG-FORM VIDEO
## Title (copy exactly)   ``` <title ≤100 chars> ```
**Alternative titles:** - … - …
## Description (copy-paste)   ``` <§4 formula; code-link line blank/channel until Phase 7> ```
## Tags   ``` <comma-separated> ```
## Pinned comment   ``` <question prompt> ```
## Thumbnail
- Pick **A — "<TEXT>"** (recommended) or **B — "<TEXT>"** and upload the matching `thumbnail-candidate-*.jpg`.
## Upload settings checklist (long-form)
- [ ] Visibility: **Schedule — <Day Date>, <Time> IST** (pair-day pattern §7)
- [ ] Audience: **Not made for kids** · Category: **Education** · Language: English · Licence: Standard
- [ ] ✅ AI/altered disclosure **Yes** (AI voiceover)
- [ ] Chapters exactly as in description (already burned in) · Optional SRT upload (Studio → Subtitles)
- [ ] End screen (last 20 s): Subscribe + best-previous card · Optional Card to a related earlier video

# 2️⃣ SHORT — "<hook>" 
**File:** `Video-00XS_…mp4` (N s)
## Title / ## Description (copy-paste, §4 Short shape) / ## Tags / ## Pinned comment
## On-screen captions (already burned into the video)
1. … (one numbered line per voiceover sentence)
## Upload settings checklist (Short)
- [ ] Visibility: **Schedule — <same Day Date>, <Time> IST**
- [ ] Set **Related video** = the long-form Video-00X on release day
- [ ] Audience: Not made for kids · Category: Education · ✅ AI disclosure ON
- [ ] Cover: first frame (custom Short thumbnail only after processing finishes)

# 3️⃣ FULL TIMED CAPTIONS — LONG-FORM (verbatim captions.srt in an srt code block)

# 4️⃣ PUBLISH CHECKLIST (all)
1. Watch each file in Drive (sound on)  2. Schedule long first, copy no URLs —
   Short descriptions need none  3. Release day: Related Video per Short + pin comments
4. Send live URLs to Arena → Phase 7 site entries  5. AI disclosure ticked on EVERY upload
```

## 6. `scheduled-upload-pack.md` — what it adds (Phase 5, generated from §5)

Same package wrapped with a scheduling header so **one file** is enough on the phone:

- Title line + "Master plan" pointer
- **Schedule table:** every upload × pair-day date × IST time × Drive file link × length
- Order rule (long earlier slot, Shorts later same day), timezone fix note (Asia/Kolkata)
- Recommended thumbnail (A) + alternative (B) — creator still confirms at upload
- The 3 pre-upload notes: thumbnail pick · code-link state (blank/channel → site link at Phase 7) ·
  Shorts need **no** link pasting (attached Related Video)
- Creator Studio steps (upload → details → Schedule → subtitles → release-day attachments → send URLs)
- Then: **verbatim copy of `upload-package…`** + SRT appendix note.
  (Build by script: header + source file + `captions.srt`; upload to Drive `03_exports/` alongside finals.)

## 7. Scheduling pattern (pair-days, India time)

| Slot | Default IST | Notes |
|---|---|---|
| Long | **5:30 PM** | ~1–1.5 h before the 7–10 PM India peak; processing ready by then |
| Short 1 | **6:30 PM** same day | Evening pre-peak; attach Related Video after it publishes |
| Short 2 (if any) | **7:30 PM** same day | Space Shorts ≥1 h apart |
| Alt. long | Sat/Sun **10:00 AM** | Weekend code-along slot when a pair-day lands on a weekend |
| Prefer | **Friday** pair-day | Strongest Shorts day in 2026 studies |

Shift rule: if a slot passes, move the **whole pair-day** to the next day keeping the pattern.
After each batch: Studio → Analytics → Audience heatmap + first-48 h per video; keep winning slots
(timing helps early views; title/thumbnail/retention dominate long-term — YouTube's own guidance).

## 8. Phase 6–7: publish handoff + site entries

**Creator (Phase 6):** schedule per pack (Studio, IST) → release day: Related Video +
pin comments + phone check → send all live URLs.

**Arena (Phase 7), only after URLs arrive** — *merge-prep exception (Videos 005–007, 27 Dec 2026):
> when a description must contain the site code-link at go-live, entries may be pre-created before
> merge with `youtubeUrl`/`youtubeId: null` (the Watch button stays hidden via `detail.js`) and
> thumbnails already final; fill the real URLs in at Phase 7. A video with two Shorts gets two
> entries: `video-00Xsa` + `video-00Xsb`.*

- `assets/data/videos/video-00X.json` (schema = Video-004's): `id` (`video-00X`),
  `title`, `description`, `longDescription` (chapters included), `category: "tutorial"`,
  `tags[]`, `thumbnail: "assets/images/videos/video-00X/thumbnail-final.jpg"`,
  `youtubeUrl`, `youtubeId`, `datePublished` (actual go-live date, IST), `duration` (from edit-notes),
  `relatedProject: null`, `sourceRepo`, `hasLiveLink: false`, `liveLink: null`, `folderLink: null`,
  `files[]`: `{name, path, language: "python", directLink: raw.githubusercontent…/main/<path>}`.
- Short entry `video-00Xs.json` similarly (its code file = the Short cut).
- Copy Arena-picked winner → `thumbnail-final.jpg`; register both in `assets/data/index.json`
  (videos array, newest first; Long `featured: true`, Short `false` — mirror the newest
  approved pack); validate JSON parses **and simulate the lookup locally** (id found in
  index → data file loads → every `files[].path` exists); commit on the working branch, push.
  ⚠️ Missing index registration = live page renders "Video not found" even though the
  per-video JSON exists (Video-009 bug, 28 Dec 2026 — this step was skipped once).
- **Then** the description code links work: `video.html?id=video-00X` resolves via
  `index.json` → `detail.js` (highlighted code + copy/download) once the entry is on `main`
  and Pages rebuilds (minutes). Arena verifies the LIVE pages render after the merge.
  The uploaded Long description intentionally leaves the FULL CODE link blank until then:
  publish-day step = paste `video.html?id=video-00X` under the FULL CODE heading in Studio
  (steps.md Step 9 item 0 — never assume it's already there).
- Update `edit-notes.md` status with live URLs + IDs (archive record).

## 9. Pre-Gate-3 QA checklist (tick every line, every video)

- [ ] Durations/specs match edit-notes; chapter timestamps in description == burned pills == voice order
- [ ] Streams probed: H.264 video + **AAC audio**; volumedetect max ≈ −1 dB; Short loops (last ≈ first frame)
- [ ] QA frames viewed: hook (no caption/text collisions), typing, payoff; thumbnail sheet seen
- [ ] Title ≤100 chars, no `< >`; description <5,000 chars (target ~1,500), **no code dump**, hashtags last
- [ ] Code-link line: blank or channel link (pre-Phase-7 state) — **no** blob link, **no** invented URL
- [ ] Short descriptions contain the exact line `see the relevant video attached to this Short 👆` and **no** paste-link placeholder/instruction anywhere in the pack (grep it)
- [ ] Tags comma-list, pinned comment, settings checklists (Education / Not made for kids / English / Standard / AI **Yes**, schedule date+IST time) present for Long **and** each Short
- [ ] SRT verbatim in package appendix + `captions.srt` in pack; burned Short caption lines listed
- [ ] Drive: finals + both packs in `03_exports/`, thumbnails in `04_upload-package/`, IDs recorded in edit-notes
- [ ] Creator Gate 3: watched files end-to-end, thumbnail A/B picked, disclosure/audience confirmed

---

*Worked examples to copy: Videos **005** (two Shorts), **006** (clean package), **007** (corrected description) —
`assets/code/video/video-00{5,6,7}/scheduled-upload-pack.md` + master `SCHEDULED-UPLOADS-005-007.md`.*
