---
name: vidkit
description: "Recreate a reference brand/product video as re-editable Remotion (React/TSX) motion graphics. Scene-detect segmentation → contact sheets → vision analysis of the motion → Remotion code → grade-and-refine to 9/10 → reusable template library. Use ONLY when there is a REFERENCE VIDEO to recreate and the value is pixel-perfect text/UI/kinetic-typography plus a re-editable, brand-swappable code artifact. Triggers: 'recreate this video', 'clone this ad in remotion', 'rebuild this video', 'vidkit', 'remotion recreation', 'turn this reference into a template'. NOT for authoring a new video from a script (use HyperFrames) or cinematic generated footage (use Flow/Omni)."
---

# vidkit — Video Recreation Kit

Reference video in → re-editable **Remotion** recreation out, plus a reusable template. Built on the
proven recreation method (segment → contact sheet → vision-read the motion → code it → grade to 9/10).

## When to use this vs the other tools (READ FIRST)
- **HyperFrames** = DEFAULT for authoring any new video from a script/concept (HTML→MP4). Unchanged.
- **Flow / Omni / Higgsfield** = cinematic, photoreal, organic generated footage.
- **vidkit / Remotion** = ONLY when (a) there is a *reference video to recreate* AND (b) the win is
  **pixel-perfect text / UI / kinetic typography** and a **re-editable, brand-swappable code** artifact.
  Remotion is code, so text and UI are flawless and re-renderable — the one thing Flow/Omni garble.
  It is our THIRD tool, never a HyperFrames replacement.

## Legal / ethical framing (non-negotiable)
The reference is a **mood-board**. We recreate to extract the *motion language* only. The shipped
deliverable ALWAYS swaps in the user's own brand, copy, logos and assets. **Never publish a
recreation still carrying the original's brand.**

## The stack it uses
- `remotion-best-practices` skill (~/.claude/skills/remotion-best-practices) — the Remotion animation
  primitives (spring, interpolate, TransitionSeries, noise, paths). vidkit REFERENCES it, never copies it.
- Node 24 + npm 11, Python 3, ffmpeg, yt-dlp. Final encode defaults to libx264; pass `--vcodec` to
  `assemble.py` to use your GPU encoder (h264_amf / h264_nvenc / h264_videotoolbox).
- Remotion renders **CPU** by default (`--gl=swangle`); GPU GL paths fail on some machines.
- Set `VIDKIT_ROOT` to your work dir (default `./vidkit-work`). Keep media on a data drive with room.
- Brand imagery: any image generator you have (Flow, Higgsfield, etc.). VO: edge-tts (e.g. en-GB-RyanNeural)
  or your own TTS.
- **Vision engine = Gemini reading the actual segment VIDEO** via the API (`scripts/gemini_describe.py`).
  Gemini natively understands video and returns frame-accurate, time-ordered motion notes — far better
  than any still. Needs `GEMINI_API_KEY` in env and `pip install google-genai`. Default model
  `gemini-pro-latest` (tracks the newest Pro; override with `--model`). Claude-on-contact-sheet is only a
  FALLBACK if the API is unavailable — never the default. (gflow is generation-only and is NOT the analyser.)

## Pipeline (10 stages — run in order; scripts in `scripts/`)
Work dir: `$VIDKIT_ROOT/<slug>/`. Full per-project layout in PLAYBOOK.md §6.

0. **Ingest** — `python scripts/ingest.py <url|path> <slug>` → `source.mp4` + `source.json`.
1. **Segment** — `python scripts/segment.py <slug>` → scene-detect (0.3) + merge <1s + 5s hard cap →
   `segments/segment_NN.mp4` + `segments.json`. **Show `segments.json` to the user as a cheap checkpoint.**
2. **Contact sheets** — `python scripts/contact_sheet.py <slug>` → per segment a 4×3 motion contact
   sheet (`contact-sheets/seg_NN.jpg`) + 5 full-res ground-truth PNGs (`frames/seg_NN/gt_*.png`).
3. **Vision analysis (Gemini reads the VIDEO)** — `python scripts/gemini_describe.py <slug>` → Gemini
   watches each segment video and writes `gemini-notes/seg_NN.md` (elements, exact text, time-ordered motion,
   easing). Default `gemini-pro-latest`. **Cross-check on-screen text against the full-res gt frames** — text
   must be char-for-char. FALLBACK only if the API is down: Read the contact sheet + gt frames yourself with
   `templates/prompts/gemini-segment-prompt.md`.
4. **Style spec** — from 3–4 full-res frames + `mcp-video image_extract_colors`, write `style-spec.md`
   (palette hex, closest Google Font, spacing, motion language) and record the user's brand swap tokens.
5. **Scaffold** — `python scripts/scaffold_remotion.py <slug>` → fresh `remotion/` project (blank
   create-video) with `templates/remotion-base/` overlaid (theme tokens, Root, SegmentShell, CPU config)
   + one `<Composition id="Seg_NN">` per segment at source fps/resolution.
6. **Code each segment** — write `remotion/src/segments/Seg_NN.tsx` from the notes + frames + style-spec,
   following `remotion-best-practices`. All colours/fonts/spacing come from `theme.ts` ONLY (one-file
   brand swap). All text typed from the ground-truth frames.
7. **Grade & refine** — `python scripts/grade_frames.py <slug> <NN>` renders stills at the 5 matched
   timestamps + builds side-by-side comparisons. Read them, score with `templates/prompts/grade-rubric.md`
   (/10), fix, repeat. **≥9 → STOP and show the user the comparison strip (manual checkpoint).** Max 4 loops.
8. **Render segment** — `python scripts/render_segment.py <slug> <NN>` → `renders/seg_NN.mp4` (CPU).
9. **Assemble** — `python scripts/assemble.py <slug>` → concat + single encode + one audio mux →
   `out/final.mp4`. Then VERIFY (ffprobe + Read frames) before claiming done.
10. **Harvest** — copy each ≥9 segment into `library/` and append `library/registry.json` (see PLAYBOOK §10).

## Before you start a new job
**Grep `library/registry.json` first.** A library hit (matching pattern/tags) can skip stages 3–7 for
that segment — copy the template, point it at new tokens, edit the text props. Every job grows the library;
that is the systemised answer to one-off Remotion comps.

## Full rules
See `PLAYBOOK.md` for the segment-analysis prompt, the 10-point quality rubric, Remotion conventions,
encode rules, asset-gen job format, template-harvest schema, and known failure modes.
