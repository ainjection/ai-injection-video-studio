# vidkit PLAYBOOK — the reusable rules

The single source of truth for how to recreate a reference video in Remotion. SKILL.md routes; this
executes.

## 1. Purpose & legal framing
Recreate a reference video's MOTION LANGUAGE as re-editable Remotion code, then swap in the user's own
brand. The reference is a mood-board. Never ship or publish a frame carrying the original's brand,
logo, or copy. If the user wants the original's exact brand kept, stop and flag it.

## 2. Tool routing (decision table)
| Situation | Tool |
|---|---|
| New video from a script/idea, branded motion | **HyperFrames** (default) |
| Cinematic / photoreal / organic footage | **Flow / Omni / Higgsfield** |
| Recreate a reference video; need perfect text/UI + re-editable code | **vidkit (this)** |
| Port an existing Remotion source to HyperFrames | `remotion-to-hyperframes` skill |

## 3. Pipeline checklist (tick per job)
- [ ] 0 `ingest.py <url|path> <slug>` → source.mp4 + source.json
- [ ] 1 `segment.py <slug>` → segments/ + segments.json → **show user, confirm count**
- [ ] 2 `contact_sheet.py <slug>` → contact-sheets/ + frames/
- [ ] 3 `gemini_describe.py <slug>` → Gemini reads each segment VIDEO → gemini-notes/seg_NN.md (prompt §4); cross-check text vs gt frames. Fallback: Claude reads contact sheet.
- [ ] 4 style-spec.md (palette/font/motion) + record user brand tokens
- [ ] 5 `scaffold_remotion.py <slug>` → remotion/ project
- [ ] 6 Code src/segments/Seg_NN.tsx (tokens from theme.ts only; text from gt frames)
- [ ] 7 `grade_frames.py <slug> <NN>` → score ≥9 (rubric §6) → **show user comparison**
- [ ] 8 `render_segment.py <slug> <NN>` → renders/seg_NN.mp4
- [ ] 9 `assemble.py <slug>` → out/final.mp4 → VERIFY (ffprobe + Read frames)
- [ ] 10 Harvest ≥9 segments → library/ + registry.json

## 4. Segment-analysis prompt (per scene)
Use when reading a `contact-sheets/seg_NN.jpg` (a 4×3 grid, reading left→right, top→bottom = time
0→end of the segment) plus the 5 full-res ground-truth frames. Write the answer to
`gemini-notes/seg_NN.md`:

1. **Canvas**: resolution, background (colour/gradient/texture), overall vibe.
2. **Elements** (top→bottom, back→front): every object — text blocks, cards, images, logos, UI chrome,
   cursors, charts. For each: position, size, colour, and z-depth.
3. **Text** (CRITICAL): transcribe EVERY on-screen word **character-for-character from the full-res
   frames**. Never paraphrase, never trust the contact-sheet thumbnail for text. List each string + where
   it sits + its font weight/size feel.
4. **Motion** (tile-pair by tile-pair): what enters/exits/moves/scales/rotates, the direction, and the
   easing FEEL (snappy spring vs slow ease). Note the timing (which tile = which fraction of the segment).
5. **Imagery**: what photos/graphics are present and their subject — flag any we must generate
   or can source free (Pexels/Pixabay).
6. **One-line summary** of the segment's motion for the library tag (e.g. "stat count-up with glass card").

## 5. Remotion conventions
- **fps + resolution match the source** (from source.json). One `<Composition id="Seg_NN">` per segment.
- **Every colour, font, spacing value comes from `theme.ts` tokens.** No hard-coded hex in components.
  This makes brand-swap a one-file edit and enforces "no one-off comps".
- Use the `remotion-best-practices` skill for primitives: `spring()`, `interpolate()` with
  `extrapolateRight:"clamp"`, `TransitionSeries`, `@remotion/noise`, `@remotion/paths` `evolvePath()`.
- **On-screen text is TYPED from the ground-truth frames**, never generated/estimated. This is why
  vidkit has zero text garble — text is code, not pixels.
- Images go in `remotion/public/` and are referenced with `staticFile()`.
- Keep each segment a self-contained component taking props (text strings, image srcs) so it is reusable.

## 6. Quality bar — the 10-point rubric
Score each rendered segment against the original (still comparisons first):
- **Layout /2** — element positions & sizes match.
- **Text fidelity /2** — every string char-for-char correct. ANY mismatch caps the segment < 9.
- **Motion timing /2** — enters/exits/eases hit at the right moments.
- **Colour + type /2** — palette and font weight match (or match the user's brand tokens on swap).
- **Polish /2** — spacing, shadows, gradients, no jank.
**Ship at ≥9/10.** Max 4 refine iterations, then escalate to the user with the best attempt + what's off.

## 7. Grade-loop protocol
Still-based comparison FIRST (cheap): `grade_frames.py` renders `remotion still` at the 5 ground-truth
timestamps and hstacks each against the original PNG. Only after stills pass do a full render. Manual
checkpoint: show the user the comparison strip before rendering the segment.

## 8. Render & encode rules
- Remotion render ALWAYS `--gl=swangle` (CPU) + modest `--concurrency` (baked into remotion.config.ts).
  Avoid GPU GL flags unless you have tested them on your machine.
- Final encode ONCE at assembly: libx264 (or your GPU encoder via `--vcodec`) + `-movflags +faststart -profile:v high -level:v 4.1
  -pix_fmt yuv420p`.
- Audio muxed ONCE at the end (never per-segment — AAC seam ticks). Music volume ≥0.5 if used.
- Keep media on a data drive with room, not the system drive.

## 9. Asset generation
If a segment needs brand imagery, generate it with any image tool you have (Flow web UI by hand or
through your own browser automation, Higgsfield, etc.), save as `scene_NN.jpg` and copy into
`remotion/public/`. Before any paid generation, send the user the prompt and the cost and wait for an
explicit go. VO via edge-tts (e.g. `en-GB-RyanNeural --rate=-2%`) or your own TTS, muxed once at assembly.

## 10. Template-harvest rules
When a segment scores ≥9:
- Copy `remotion/src/segments/Seg_NN.tsx` → `library/<pattern-name>/Segment.tsx`.
- Save its render's contact sheet as `library/<pattern-name>/preview.jpg`.
- Write `library/<pattern-name>/meta.json`:
  ```json
  { "name": "stat-count-up-glass", "tags": ["stat-reveal","glass-card","kinetic-type"],
    "durationFrames": 150, "fps": 30, "resolution": "1920x1080",
    "tokenDeps": ["accent","bg","fontHeading"], "source": "<slug>", "score": 9.5, "date": "YYYY-MM-DD" }
  ```
- Append the same object to `library/registry.json` (array).
- Reuse: on a new job, grep `registry.json` by tag; a hit means copy the template, repoint tokens, edit
  text props — skip stages 3–7 for that segment.

## 11. Known failure modes → fixes
1. **Remotion GPU render fail (nvcuda).** → `--gl=swangle` everywhere; hardware encode only at assembly.
2. **Vision engine.** → Gemini reads the segment VIDEO via API (`gemini_describe.py`, `gemini-pro-latest`) — this is the PRIMARY engine (needs GEMINI_API_KEY + google-genai). Claude-on-contact-sheet is the fallback only if the API is down. gflow is generation-only, not the analyser.
3. **Text garble / fidelity miss.** → text typed char-for-char from full-res frames; rubric caps < 9 on any mismatch.
4. **Token blowup on long video.** → ≤60s in v1; one segment in context at a time; notes saved to disk; downscaled contact sheets; optionally one subagent per segment.
5. **Scene-detect over/under-splits.** → merge cuts <1s, 5s hard-cap fallback, show segments.json before Stage 2.
6. **npm/scaffold rot.** → pin Remotion version; overlay our remotion-base config.
