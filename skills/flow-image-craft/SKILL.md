---
name: flow-image-craft
description: How to write image prompts and EDIT prompts for Google Flow (Nano Banana). Use before any Flow image job - new image, change-only edit of an existing tile, character/cast plate, location plate, thumbnail. Distilled from banana-claude v3 (MIT, AgriciDaniel) and adapted to Flow's image mode.
---

# Flow image craft

Flow image generations have been free on the plans tested (check yours). Iterate at the
still stage. This skill is about WHAT to write, whether you submit in the Flow web UI by
hand or through your own browser automation.

## 1. Brief before prompt (30 seconds, in your head or in PLAN.md)

- GOAL: asset, where it goes, what a viewer must recognise. "Bus plate" is not a goal.
  "Side-on plate of the delivery van, full length, driver at the wheel, for video reference slot 3" is.
- FACTS: what is true and must appear (counts, colours, who is in it).
- LOCKS: what cannot drift. FREEDOMS: what the model may interpret.
- REVIEW TESTS: 2-4 visible pass/fail conditions written BEFORE generating.
  ("Exactly four dogs." "Driver visible behind the windscreen." "Kerb on the near side.")

The brief is the source of truth. The prompt is compiled from it.

## 2. Flow-specific rules

- First sentence = the tile TITLE. Short, distinct, never reused in a project
  ("Four dogs line up."). Flow names the tile from it; the next job references it.
- REFERENCE = an existing library tile, attached through the + (ingredients) picker. Search
  by a short distinctive substring of its title; picker names are truncated, so check the
  preview. Confirm the chip shows in the prompt box BEFORE sending. If it is not attached,
  the reference was NOT used, whatever the picture looks like.
- A LOCAL file goes in with Upload media in the same picker; again, confirm the chip.
- Before ANY job confirm the Flow tab shows the intended image model (Nano Banana 2.1 at the
  time of writing) and the aspect. An "image" job once ran on a video model and spent credits.
- Stop on the first error. Never loop or re-queue failed attaches.
- Book page stills and small-object edits on a real photo are better done with a paid
  editing model (e.g. gpt_image on Higgsfield). Before any paid generation, send the user
  the prompt and the cost and wait for an explicit go.
- Flow imagery carries an invisible watermark; platforms such as TikTok may auto-label a
  video using it as AI. Warn the user first.
- In the prompt, name the reference as "Image 1 is ..." and give it ONE job:
  identity/geometry, composition, palette, or texture. Not all four unless intended.
- Aspect via settings; no model field; one job at a time.

## 3. Patterns

NEW IMAGE
  <Title.> Create <asset> for <use>. <Subject, action, context>. Composition: <focal
  point, viewpoint, scale, negative space>. Look: <medium, palette, edges>. Lighting:
  <source, direction, softness>. Keep: <locks>. No text anywhere.

CHANGE-ONLY EDIT (reference = the tile to edit)
  <Title.> Image 1 is the original. Change ONLY <target> to <new state>. Keep exactly
  the <identity, pose, geometry, crop, lighting, background> of Image 1. Blend the change
  with the existing perspective, shadows and reflections. Do not restyle or rebuild any
  untouched area.
  If the edit damages identity, go back to the ORIGINAL tile. Never edit a degraded edit.

CAST / CHARACTER PLATE (reference = the master line-up)
  <Title.> Image 1 is a line-up of N characters. Make a new picture containing ONLY
  <named subset>, copied exactly with the same faces, colours, clothes and proportions,
  <arrangement>, same plain background, same style. No other characters, no props, no text.
  Rule: the plate attached to a scene shows ONLY that scene's cast. A bigger sheet is an
  instruction to include everyone on it.

IDENTITY CARD (keep one per character in PLAN.md; paste the relevant lines, don't say
"the same character"): face/build, signature clothing and marks, what MAY change (pose,
expression, setting, light).

LOCATION PLATE: put the GEOMETRY you need in the picture (road, kerb and pavement on the
near side; door facing the kerb). A correct picture teaches better than more words.

## 4. What not to write

- Do not describe the region you want left alone in loving detail. Attention summons it
  (the doorway floor grew a step three takes running). Say the lock once, positively.
- Do not name the forbidden object ("no ramp" -> ramp). Describe the correct state.
- Quality words ("best quality", "8k") add little. Observable controls beat adjectives.
- ALL CAPS is not adherence. Put critical locks EARLY and label them.
- Never make a "wrong way" reference image. A wrong picture is a wrong instruction.

## 5. Review the pixels, every time

Open the downloaded file at full res (not the Flow thumbnail). Run the review tests.
P0 (any fail = not usable): required subjects/counts present; locks held; identity and
geometry right; requested edit happened without collateral damage; crop fits the use.
P1 (craft): clear focal point, motivated light, plausible materials/anatomy/perspective.
Verdict: PASS / TARGETED FIX (one delta from the ORIGINAL tile) / REGENERATE (fix the
brief first). Never average several candidates; pick one, then change one variable.

Recovery table: generic -> recommit to a specific direction; identity drift -> reattach
the canonical tile and narrow the change; wrong count -> per-scene cast plate; edit
collateral -> restart from the original with a change-only prompt; text wrong -> freeze
copy, or add it afterwards with our own tooling.

## References
`references/banana-claude-prompt-engineering.md`, `references/banana-claude-review-and-recovery.md`
(MIT, AgriciDaniel, banana-claude v3.0.0; licence in `references/LICENSE-banana-claude-MIT.txt`).
Ignore their API/billing/approval plumbing. Any video or other paid generation waits for
the user's explicit go after seeing the prompt and the cost.
