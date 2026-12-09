# vidkit grade rubric (score a rendered segment vs the original)

Compare the rendered stills against the ground-truth frames (grade/seg_NN/compare_*.jpg, left=original,
right=yours). Score each axis out of 2. Ship at **≥9/10**. Max 4 refine iterations, then escalate.

| Axis | /2 | What "2" means |
|---|---|---|
| **Layout** | /2 | Element positions and sizes match the original at each timestamp. |
| **Text fidelity** | /2 | Every on-screen string is char-for-char correct. **Any mismatch caps the segment < 9.** |
| **Motion timing** | /2 | Enters/exits/scales/eases happen at the right moments with the right feel. |
| **Colour + type** | /2 | Palette + font weight match the original (or the user's brand tokens after swap). |
| **Polish** | /2 | Spacing, shadows, gradients, corner radii; no jank, no popping, no overlap bugs. |

Scoring notes:
- Judge motion from the sequence of stills (0/25/50/75/100%), not a single frame.
- If text is wrong, fix it first — it's the cheapest high-value correction and it caps the score.
- Record the score + what's off in your message to the user at the checkpoint.
