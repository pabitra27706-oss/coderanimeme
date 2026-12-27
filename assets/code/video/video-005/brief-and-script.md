# Video-005 — Recursive Cherry Blossom Tree 🌸 (Gate 1 approved 26 Dec 2026)

> Status: ✅ **Gate 1 APPROVED by creator** (topic = Recursive Cherry Blossom Tree,
> format = barbell: long-form + 2 Shorts). Code written + mock-tested (see Honest test note).
> No voiceover yet (Gate 2, after creator recordings). Next: creator records per
> `recording-instructions.md` → uploads to Drive → says "uploaded".
> Drive folder already exists: `CoderAnimeMe - Video-005 - Recursive Geometry`
> (`1KdaSgGlMCTtOMolPO_VUmVX8jZY7W7Oh`, created 26 Dec 2026, still empty).
> This follows `skill.md` + `docs/youtube-workflow/` (9-phase workflow, 3 gates).

## Why this is the "super good" next video

Video-004 (Lotus, published today) taught **sine + rotation**. Another flower
would repeat that lesson. Video-005 teaches the *next* core idea — **recursion** —
with a result that is bigger, more surprising, and more shareable:

| Test | This idea |
|---|---|
| New skill, not a repeat | ✅ Recursion (a function calling itself) — the bridge from beginner loops to real programming thinking |
| Frame-1 wow | ✅ A full pink cherry-blossom canopy growing, timelapse, on channel navy |
| One-line promise a stranger gets instantly | ✅ "This tree wasn't drawn. It grew — from one function calling itself." |
| Thumbnail-proof | ✅ Real output, pink-on-navy, 3-word text: **IT GROWS ITSELF** |
| Loopable Short | ✅ Seed → bare branch → full blossom → back to seed (last frame = first frame) |
| Remixable by beginners | ✅ Change 3 numbers = winter / autumn / neon-night tree (comment-bait + pinned-comment prompt) |
| Fits existing assets | ✅ Reuses the Drive Video-005 slug, lotus navy/pink palette, CodeType + Pydroid recording flow, `voice-00` |
| Atomisable | ✅ 1 long shoot → 2–3 Shorts (see below), the proven Video-004 barbell |

Runners-up considered (ask at Gate 1 if you prefer one):
- **Sunflower golden-angle spiral** (137.5°) — beautiful maths magic, and it answers
  the Video-004 pinned comment ("sunflower 🌻 or rose 🌹?"), but it's flower #4 in a row.
- **Hypnotic animated spirograph/mandala** — perfect loop, less teaching payoff.

## Brief (Phase 0)

- **Working title (recommended):** `One Recursive Function Grows a Cherry Blossom Tree 🌸`
  - Alt A: `I Coded a Tree That Grows Itself | Python Turtle`
  - Alt B: `Recursion in Python: 20 Lines → a Blossom Tree`
- **Format (recommended):** Barbell, exactly like Video-004 —
  long-form 16:9 ≈ **4–5 min** (proof-first hook <20 s, chapters), then atomise 2 Shorts.
  Fast alternative: one 35–45 s Short only (Video-003 style).
- **One-line promise:** Draw a cherry-blossom tree in Python Turtle — no image, no drawing app,
  just one branch function that calls itself smaller and smaller until a canopy blooms.
- **Frame 1 / first 10 s:** the finished blossom tree, full frame, *already growing* in timelapse
  (real render of the code's drawing calls — never AI-faked, per workflow rule 3).
- **Code taught on camera:** `cherry_tree.py` — full readable version for the long-form
  (4,527 chars / 136 lines, at 50 cps ≈ 90 s of typing, split across chapters like Video-004),
  plus `short/tree-short.py` — compact comment-free cut (2,599 chars) for the Shorts at ~85 cps
  (≈31 s typing). Both compile; tested with a mock-turtle harness in the sandbox (no
  display/tkinter here), real Turtle window recorded by the creator (Phase 3).
- **Honest test note (26 Dec 2026):** mock-turtle replay = **2,046 drawing ops**
  (511 branches = 2⁹−1 for depth 8, 1,024 blossom circles), bounds x −244…265 / y −215…211
  inside the 900×700 window; full and short files produce identical op counts.
  Replay saved as `tree-preview.png`; falling-petal motion verified by running `fall_petals()`
  (256 tips saved, 36 petals sampled, sway + fall loop runs clean) with animated preview
  `tree-falling-petals.gif`. The real Turtle window only the creator can record.
- **How it works (the whole secret in 3 beats):**
  1. One branch = go forward, come back, turn. Draw it once = a twig.
  2. **Recursion:** at the branch tip, call `branch()` twice with smaller length
     (left + right) — each call does the same, down to depth 0. Depth 8 ≈ hundreds of branches
     from ~15 lines.
  3. **Colour by depth:** trunk brown → pink tips; at depth 0–1 add blossom dots.
  4. **Motion:** save the 256 tips, then let 36 blossoms/leaves drift down, swaying (creator request, 26 Dec).
     Same code + 3 tweaked numbers = autumn / winter / neon versions.
- **Loop ending (Short):** full blossom canopy (first frame) → typing → tree re-grows → canopy
  holds = first frame again. Seamless loop → rewatch % is the Shorts ranking signal.

## Chapters (tentative — finalised to the edit at Gate 2, like Video-004)

```
00:00 The finished tree (hook — it grows itself)
00:18 What we'll build: one branch, one idea
00:40 Setup: navy screen, tracer(0)
01:00 One branch: forward, back, turn
01:35 The recursion reveal: branch() calls itself
02:20 Left, right, smaller: depth & the 2^n explosion
02:55 Colour by depth, blossom tips + falling petals
03:35 One code, four seasons: spring / autumn / winter / neon
04:05 Run it + variations to try
04:25 Recap & what's next — Code. Create. Grow.
```

Retention design (from `01-research-2026.md`): re-hooks at **01:35** (recursion reveal —
the "wait, it calls *itself*?" moment), **02:55** (first pink blossom appears),
**03:35** (four-seasons remix — a second payoff so viewers don't leave at the first one).
Pattern interrupt every 15–20 s; burned-in captions throughout.

## Voiceover script (DRAFT — final timing set to the recordings at Gate 2)

> Narration order MUST match the typing clip's file order (Video-004 lesson).
> ≈130–150 wpm → ~600 words ≈ 4½ min. Final lines re-timed to CodeType speed at Gate 2.

> **[00:00 · finished tree growing full-screen]** This cherry blossom tree was not drawn. It grew — from one small Python function that calls itself. No image, no drawing app. Just Turtle, a branch, and recursion. In the next few minutes, I'll grow it with you, twig by twig.
>
> **[00:18 · roadmap over tree]** Here's the route: first, draw one branch. Then the big secret — teach that branch to grow two smaller branches at its tip, and those to grow two more. Finally, colour every level from brown trunk to pink blossom, and remix the seasons with three numbers.
>
> **[00:40 · setup typing]** Start with the stage: a tall window, deep navy background — our channel colour — and `tracer(0)`, so nothing appears until we say `update()`. That switch is what lets the whole tree bloom at once on camera instead of crawling line by line.
>
> **[01:00 · one branch]** One branch is beautifully simple: go forward, draw a line. Come back the same distance, so the turtle returns to exactly where it started. Everything else in this video is just repeating that idea smaller. Width shrinks as branches get thinner, so the trunk looks thick and the twigs look fine.
>
> **[01:35 · recursion reveal]** Now the line that grows a forest. At the tip of this branch, we turn left… and call `branch()` again — the same function, on itself — with a shorter length. Then turn right, and call it again. A function calling itself is called *recursion*, and it's how real programmers describe patterns that contain smaller copies of themselves. Trees in nature do exactly this. Now the code does too.
>
> **[02:20 · depth]** Each call must know when to stop, so we pass a depth. Depth eight splits into two, then four, then eight… five hundred and eleven branches from fifteen lines of code. Every level shrinks to about three quarters of its parent — with a little randomness, so no two branches match — and turns randomly left or right, all from one fixed seed. Try depth five for a sapling. Try eleven and watch it explode.
>
> **[02:55 · colour + blossom]** Colour is by depth. Deep branches are brown; as depth falls toward zero, the colour melts through pink. And at the smallest twigs — depth one and zero — we stamp soft pink blossom dots at the very tips. That is the whole canopy: not one picture, hundreds of tiny decisions by one function. And now — motion. We saved every tip position along the way, so the last step is easy: pick thirty-six blossoms, a few green leaves among them, and let them drift down, each swaying at its own pace. Watch how the tree stops being a picture and starts being a moment.
>
> **[03:35 · four seasons]** Now the magic trick. Change three numbers and the same code grows a different tree: blossom pink for spring, orange and gold for autumn, bare brown twigs with white tips for winter, or neon pink and cyan for a night tree — our channel colours. One algorithm, four seasons. Which one is yours?
>
> **[04:05 · run + variations]** Run the file and the tree grows trunk to blossom. Make it yours: bend the turns for a weeping willow, add a leaning trunk, or drop blossom dots along a riverbank for a whole grove. Every experiment is a one-line change.
>
> **[04:25 · recap/CTA]** So remember: one branch, called smaller and smaller, makes the tree. The full code is linked below — copy it, run it, and grow your own. If this grew something for you, subscribe and code with me. Code. Create. Grow.

## CodeType Studio plan (filled after Gate 1, once code exists)

- Long-form: 16:9 · 1080p · MP4 · **50 cps** · Humanize ON · Typos OFF · Sound OFF (voiceover covers)
  · Font Large · Tokyo Night · Newline pause 300 ms · End buffer 2 s · Watermark `@coderanimeme` · Minimap ON.
- Short cut: 9:16 · 1080p · MP4 · **~85 cps** typing `short/tree-short.py` (2,599 chars ≈ 31 s) · Minimap OFF (phone clutter).
- Speed check before recording: `speed_cps = code_chars ÷ (spoken_s − hook_s − payoff_s)`.
- **Use CodeType's own Record → MP4 export. Do not screen-record CodeType.**

## Recording shot list (Phase 3 — creator, ~5 min, after Gate 1 + Drive pack)

1. **Output video — Arena-generated, no creator recording** (creator decision 26 Dec):
   mock-turtle replay of `cherry_tree.py`'s drawing calls encoded as
   `output-spring-1080p.mp4` + seasons clips (autumn/winter/neon), in Drive `01_code/`.
   Creator only records the two CodeType typing clips below.
2. `02-typing-long.mp4` — CodeType Studio (16:9 settings above) typing `cherry_tree.py`, own MP4 export.
3. `03-typing-short.mp4` — CodeType 9:16 at ~85 cps typing `short/tree-short.py` (for the atomised Short).
Upload the 2 typing clips to Drive `02_recordings-from-you/`, then say "uploaded".

## Atomised Shorts (from the same shoot — Video-004 barbell)

- **005S-A "It grows itself" (~35 s):** canopy frame 1 → typing → re-grow → canopy (seamless loop).
  Caption: *One Python function calling itself grows this whole tree 🌸*
- **005S-B "Four seasons, three numbers" (~30 s):** spring → autumn → winter → neon flips.
  Caption: *Change 3 numbers, grow a new season 🍂❄️🌌* — the share/save magnet.
- Publish long first, then set it as each Short's related video (Video-004 lesson).

## Thumbnail brief (Phase 4c — Arena generates 2, creator picks at Gate 2)

- Base: REAL finished-tree frame from `output-spring-1080p.mp4` (mock replay of the code's
   own drawing calls — never AI-fake the output).
- Text (≤3 words, huge, phone-readable in 2 s): **IT GROWS ITSELF**
- Style: channel navy `#0b1020`-ish bg, pink `#ff4d6d` → cyan `#00c2ff` glow accent.
- Long-form 1280×720 + text-free `thumbnail-clean.jpg` backup (Video-003/004 pattern).
  Shorts: frame-1 crop is the cover — design canopy centre-safe for 9:16.

## Upload package sketch (Phase 5 — written in full at Gate 3)

- **Title:** One Recursive Function Grows a Cherry Blossom Tree 🌸
- **Pinned comment:** "Which season should I code next — spring 🌸, autumn 🍂, winter ❄️ or neon night 🌌? Full code linked — try depth 11!"
- **Tags:** python turtle, recursion python, fractal tree python, python tutorial for beginners,
  creative coding, generative art, draw with python, coderanimeme
- **Disclosure:** tick YouTube's altered/AI content box for the AI voiceover (honesty rule).
- **Phase 7:** `video-005.json` (+ `video-005s.json`) registered newest-first in `index.json`.

## Gates — what happens next

1. 🚦 **Gate 1 (now):** creator approves/changes topic + format + title + this script.
   *No voiceover is generated before this.*
2. Arena writes + tests `cherry_tree.py` & `short/tree-short.py`, builds the Drive pack
   (01_code / 02_recordings-from-you / 03_exports / 04_upload-package), sends the shot list.
3. Creator records → uploads to Drive → says "uploaded".
4. 🚦 **Gate 2:** Arena edits (hook/typing/payoff, −14 LUFS, captions), thumbnail candidates + voice sample.
5. 🚦 **Gate 3:** final file + upload package approved → creator uploads to YouTube → Arena archives on the site.
