---
name: edit-director
description: AI edit director for raw video. Watches a clip and produces an approvable Edit Decision List (EDL) — timestamped cuts, zoom punch-ins, b-roll slots, caption emphasis, reframe and music notes, each with a plain-English reason. Use when the user wants editing guidance on a raw recording ("where should I cut this", "what edits would make this better", "mark up this video", "edit plan", "edit director"). Milestone 1 = the plan only; the user ticks/crosses every edit before any renderer runs.
---

# edit-director

Turns a **raw video** into an **approvable edit plan**. It does NOT render. It reads the
footage with free local tools + one Gemini pass, applies the encoded rules in
`reference/edit-rules.md`, and writes a checklist the user approves edit-by-edit.

This is milestone 1 of the "AI Edit Director" (Option B). The renderer that applies
approved edits via ffmpeg + `npx hyperframes` is milestone 2 — not built yet.

## When to use
- "Where do I cut this?" / "what edits would help?" / "mark up this clip" / "edit plan".
- Before posting a raw talking-head, screen-recording, or UGC clip.

## How it works (4 layers, each degrades gracefully)
1. **silence** — ffmpeg `silencedetect` → `cut` edits for dead air (auto).
2. **filler** — `faster-whisper` word timings → `cut` edits for um/uh/like/so (auto).
3. **loudness** — ffmpeg `ebur128` momentary loudness peaks → `zoom` punch-ins (taste).
4. **gemini** — one native video pass → hook score, zoom targets, b-roll slots, caption
   emphasis, reframe, music dynamics (taste).

Mechanical edits (`auto:true`) are safe to apply once approved. Everything that changes
meaning/tone/look (`auto:false`) always wants a human eye, guided by these house rules
(frontload-motion, no Ken Burns, music ≥0.5, VO dominates, no text in white boxes,
portrait reflow-not-rescale). The mapping lives in `reference/edit-rules.md`.

## Run it
```bash
python ~/.claude/skills/edit-director/scripts/analyze.py "<video>" --now "<ISO timestamp>"
```
Flags: `--outdir DIR` · `--no-gemini` (mechanical layers only) · `--whisper-model small.en`.
Pass `--now` from the session (the script has no clock).

Outputs to `<video-dir>/edit-director/`:
- `editplan.json` — the EDL (conforms to `schema/edl.schema.json`); every edit `approved:null`.
- `editplan.md` — the human checklist; tick `[x]` to approve, leave `[ ]` to reject.
- `transcript.txt` — timestamped transcript for reference.

## Workflow for the agent
1. Confirm the source video path. If none given, ask for one.
2. Run `analyze.py` with `--now` set to the current ISO timestamp.
3. **Present `editplan.md` to the user and walk the edits** — they approve/reject each. Be
   blunt about the low-confidence ones (loudness zooms especially).
4. Write their decisions back into `editplan.json` (`approved: true/false`).
5. Stop. The renderer (milestone 2) is not built — do not claim edits were applied.

## Dependencies
- ffmpeg/ffprobe (the renderer should use your GPU's hardware encoder, or libx264).
- `pip install faster-whisper google-genai`.
- Set GEMINI_API_KEY (or GOOGLE_API_KEY) in your environment, or in a `.env` in the
  working directory or next to the script. Never hardcode keys.

## Not yet built (milestone 2)
Renderer: read `editplan.json`, apply `approved:true` edits — cuts via ffmpeg
trim/concat (invert the cut list into keep-ranges), zoom/caption/
b-roll via HyperFrames, reframe via crop. Validate output with ffprobe + frame extract
(verify-before-claiming-done) before handing back.
