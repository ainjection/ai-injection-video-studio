---
name: notebook-skool
description: Take a NotebookLM notebook and ship a complete Skool lesson pack — branded chalk PDF slide deck, vertical TikTok-style reel with edge-tts voiceover, and a Skool classroom post markdown. Optionally schedules the reel cross-platform via Blotato. Use when the user asks for a "skool lesson", "skool drop", "lesson pack from notebook", or "/notebook-skool".
---

# /notebook-skool — Notebook → Skool lesson pack

A single NotebookLM notebook goes in. A complete Skool lesson pack comes out: branded chalk PDF deck + 1-2 min vertical reel + classroom post markdown + (optional) Blotato cross-platform schedule.

This skill is the locked output of earlier experiments. Don't deviate from the recipe without the user's explicit go.

## What's in scope vs out of scope

| In scope | Out of scope |
|---|---|
| NotebookLM PDF slide deck (chalk + 3D object style) | NotebookLM video overview generation |
| Vertical 1080×1920 reel with edge-tts voiceover written by us | Mashup of NB audio + our visuals |
| Skool classroom-post walkthrough markdown | Long-form 5-10 min video output |
| Blotato cross-platform schedule (YT Short + FB Reel + X + LinkedIn) | Posting to any account the user has not named for this |

The mashup pipeline (NotebookLM voiceover + our slides) was tried and rejected (audio glitches, mismatched narration). Don't propose it.

## Defaults (locked)

| Knob | Default |
|---|---|
| Brand colours | Cyan `#00d4ff` primary · Magenta `#ff00d4` secondary · Deep navy `#0a0e1a` bg · Off-white `#f5f5f5` text |
| Slide count | 10 |
| Slide design | Chalk + 3D-object-floating, dashed cyan border, lightning-bolt top-right corner icon, NotebookLM-default narrator-script (only used for the PDF, not the reel) |
| Reel resolution | 1080×1920 vertical |
| Reel voiceover | edge-tts `en-GB-RyanNeural` (UK male) — written BY US to match OUR slides |
| Reel per-slide duration | ~6-10s, matched to VO length |
| Reel branded header | "AI INJECTION" in cyan Caveat font, top band on deep navy |
| Reel caption position | Bottom chalk-style band, cyan handwritten |
| Cross-platform schedule | YouTube + Facebook page + X + LinkedIn at one synchronised time (get account ids from `blotato_list_accounts`) |
| Output dir | `<work-dir>/skool-pack/<slug>/` |

## The 5 phases + 2 sign-off gates

```
1. RESOLVE NOTEBOOK + SUMMARY     ── auto
2. GENERATE PDF SLIDE DECK        ── auto, ~10 min wait
3. SHIP PDF TO USER               ── GATE 1 (sign off PDF before render)
4. RENDER VERTICAL REEL           ── auto, ~3 min
5. SHIP REEL + WALKTHROUGH        ── GATE 2 (sign off before cross-platform schedule)
```

### Phase 1 · Resolve + summarise

- Parse user arg (notebook ID, partial ID, or title fragment)
- `python -m notebooklm use <id>` to set active
- `python -m notebooklm summary` to get AI-generated overview
- Pick lesson title + 10-slide topic structure from the summary
- `mkdir -p <work-dir>/skool-pack/<slug>/{slides,vo,clips,broll}`

### Phase 2 · Generate PDF slide deck

Use the locked chalk-style prompt from [reference/chalk-deck-prompt.md](reference/chalk-deck-prompt.md). The template includes:
- 10 slides with one 3D object floating per slide
- Cyan title, chalk body, magenta dashed connectors
- Lightning-bolt icon top-right on every slide
- Dashed cyan border on every slide
- Brand colours injected as hex codes

Fire: `python -m notebooklm generate slide-deck "<FILLED PROMPT>" --format presenter --notebook <id>`

Poll `python -m notebooklm artifact list --notebook <id>` every 3 min until status=completed (10-12 min typical).

Download: `python -m notebooklm download slide-deck <output_path> --notebook <id>`

### Phase 3 · GATE 1 — Ship PDF to user

Show the user the PDF with a short summary. Wait for an explicit "go" before continuing — the rest of the pipeline depends on the PDF being right.

### Phase 4 · Render vertical reel

Use the locked recipe from [reference/vertical-render-recipe.md](reference/vertical-render-recipe.md). Steps:

1. Extract 10 PDF pages → high-res PNGs using `lib/pdf_to_pngs.py`
2. Write VO script — one ~6-10s narration line per slide, written to MATCH our slides (not NotebookLM's narrator script). Punchy, conversational UK English, no corporate jargon.
3. Generate edge-tts MP3s per slide
4. Use `lib/render_vertical.py` to render the full reel — single ffmpeg invocation per scene with AI Injection cyan header + chalk caption bottom band + slide centered with bob motion + audio synced

**Hard rules** (from earlier lessons):
- Never re-slice the audio per segment. Each segment uses its own edge-tts MP3 as input — no audio extraction from a longer track.
- Never mix in NotebookLM's voice-over. Our slides, our script, our voice.
- Don't try 92-cut sub-cuts of the same image — bob motion ≠ image change.

### Phase 5 · GATE 2 — Ship reel + walkthrough + offer schedule

Show the user:
- The vertical MP4
- The Skool walkthrough markdown (use [reference/skool-walkthrough-template.md](reference/skool-walkthrough-template.md))
- One-line offer: "Want me to schedule this to YT/FB/X/LinkedIn at 09:00 BST tomorrow?"

If the user says "go": schedule all platforms in one Blotato batch at the same time.

## Hard rules

1. **One sign-off gate per spend event.** Don't render the reel before the PDF is approved. Don't schedule before the reel is approved.
2. **Keep media out of the system drive** if space is tight: set `<work-dir>` to a data drive.
3. **Never post without approval.** Social posts wait for the user's explicit go at Gate 2.
4. **Brand colours are locked.** Don't deviate to "match the source" — every AI Injection lesson is cyan/magenta on navy.
5. **Reel script must match OUR slides**, not NotebookLM's narrator script. We're not re-narrating their video; we're writing fresh narration for our PDF.

## Workflow checklist (for the agent)

1. Parse notebook arg + resolve with `notebooklm use`
2. Get summary
3. Pick lesson title + 10 slide topics
4. Fire `notebooklm generate slide-deck` with chalk prompt template filled
5. Poll artifact every 3 min until completed
6. Download PDF to `<work-dir>/skool-pack/<slug>/deck.pdf`
7. **GATE 1** — show the PDF to the user, wait for "go"
8. Extract PDF pages → PNGs
9. Write 10 VO scripts matching our slides
10. Generate 10 edge-tts MP3s
11. Render vertical reel via lib/render_vertical.py
12. Write Skool walkthrough markdown
13. **GATE 2** — ship reel + walkthrough, offer schedule
14. If approved: fire 4 Blotato posts at synchronised time

## Files

- [reference/chalk-deck-prompt.md](reference/chalk-deck-prompt.md) — the locked 10-slide prompt template
- [reference/vertical-render-recipe.md](reference/vertical-render-recipe.md) — ffmpeg per-scene render recipe (proven 2026-05-12)
- [reference/skool-walkthrough-template.md](reference/skool-walkthrough-template.md) — classroom-post markdown structure
- [lib/pdf_to_pngs.py](lib/pdf_to_pngs.py) — PDF page extraction helper
- [lib/render_vertical.py](lib/render_vertical.py) — single-scene vertical renderer

## What this skill is NOT

Not a generic "video maker". Not a long-form YouTube content generator. Not a YT-remix tool (that's `/yt-remix`). Not a sales-deck generator.

This skill makes ONE thing: a 10-slide chalk deck PDF + matching ~1-2 min vertical reel for Skool/Reels/Shorts distribution, packaged as one drop.
