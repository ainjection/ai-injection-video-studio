---
name: video-quality-pass
description: Make AI-generated video look professionally shot instead of "AI slop". A prompt-grammar cheat-sheet for cinematic generation + a per-model routing table + a mandatory anti-slop post pass (grade, grain, sound, motion). Use when generating or finishing ANY AI video — ads, reels, product, faceless — or when output looks cheap/plastic/floaty. Triggers "make this look better", "it looks AI", "quality isn't there", or as the generation+finish standard for the HyperFrames/Flow pipeline.
---

# Video Quality Pass (anti-slop)

The gap between amateur and pro AI video is **80% prompt grammar + post + reference
discipline, not the model**. Quality leaks at grade/grain/audio/reference — fix those
before blaming the generator. Two halves: prompt it right, then finish it right.

## A. Generate right — prompt grammar

**Formula (Veo 3.1 framework):** `[Cinematography] + [Subject] + [Action] + [Context] + [Style & Ambiance]` — front-load the camera, end with the grade. Stack a term from EACH layer in every prompt:
- **Camera move** (kills the dead-centre AI look — always name one): dolly in · tracking shot · slow push · crane up · 180° arc · POV · locked-off.
- **Shot / lens:** ECU/medium/wide · shallow depth of field · 85mm lens · macro · deep focus.
- **Lighting** (always name a setup + a source): soft morning light · hard key with deep shadows · practical neon · golden-hour rim light · moody low-key.
- **Film-stock / grade:** shot on 35mm slightly grainy · Kodak Portra tones · cool blue tones · photorealistic cinematic.

Example: *"Macro tracking shot orbiting a [product] on wet slate, hard key light with soft fill, dewdrop specular highlights, shallow depth of field, commercial studio look, 4K, photoreal."*

- **Negatives = describe what you WANT** ("desolate empty landscape", not "no buildings"). Explicitly ban tells: `no morphing, no warped hands, no plastic skin, no floaty motion`.
- **Timestamp prompting** (Veo) for multishot in one clip: `[00:00-00:02] medium shot… [00:02-00:04] reverse…` + explicit `SFX:` / `Ambient:` lines (synced native audio is a big realism multiplier).

## B. Route to the right model
- **Spend guard: confirm the prompt and cost with the user before any paid generation** (Google Flow video, Veo,
  Kling, Seedance, Higgsfield and similar are all paid). Tests at 720p; 1080p only after the user approves the cut.
- **Stills first, cheap:** iterate on the hero still with an image model (Google Flow's image models such as Nano
  Banana are cheap or free on many plans), show the user, then go image-to-video.
- **Flow video (paid):** Omni in agent mode is a good default. Veo 3.1 Fast or Lite for tests; the Quality tier costs
  far more for little gain on social work.
- **Cheap promo and product clips:** a fast/flash tier (e.g. Kling Flash) at 720p, or Flow.
- **Premium models (e.g. Seedance):** hero or client-paid work only.
- If a provider fails on balance or auth, tell the user which one you switch to and what it costs.

## C. Consistency playbook
1. Lock the hero **still FIRST** (Nano Banana 2); character sheet = same face 3–4 angles.
2. **Reference-image the video, don't text-describe it** — feed the still as image-to-video / Ingredients / multi-ref.
3. **First-frame + last-frame** control to chain shots (end frame of A = start frame of B).
4. **Lock the seed** + keep the prompt identical across shots; change only action/camera.
5. Establish lighting/tone in frame 1; re-anchor with a fresh reference on hard scene changes.

## D. The anti-slop POST pass — MANDATORY before any video ships
Ranked by impact (do 1–3 always):
1. **Colour grade every clip + one consistent LUT** — match exposure/contrast/temp across shots. THE single highest-impact fix; uneven grading is the #1 amateur tell.
2. **35mm grain overlay at 10–15% opacity** — kills the too-clean plastic look; cuts "this is AI" detection ~40%.
3. **Sound:** room tone + ambient SFX under everything, mix to **-14 LUFS**. Absent ambient screams AI. (Music ≥0.5 per house rule; duck under VO.)
4. **Speed-ramp 10–15% + motion blur** (optical flow) — gives floaty/over-smooth motion real weight.
5. **Vary cut length** — uniform 3–4s clips is a structural tell; cut to rhythm.
6. **Selective mask/patch** warped hands or morphing regions instead of re-rolling the whole shot.

## E. Anti-slop checklist (tell → fix)
- Plastic/waxy skin → grain + prompt pores/asymmetry/skin texture.
- Morphing (hair/fingers/edges) → shorter clips, mask/patch, regen only the region.
- Dead eyes / flat VO → processed VO with breath+emphasis, close-up eye light.
- Floaty physics → speed-ramp + motion blur + prompt "weight transfer, grounded".
- Over-smooth motion → 10–15% speed change + optical flow + grain.
- Flat lighting → name a lighting setup + practical sources; grade for contrast.
- Dead-centre framing → always name a camera move.
- Too clean → subtle handheld shake / grain / lens flare.

Bottom line: lock references, name camera+light in the prompt, and NEVER ship without
the grade+grain+ambient pass. That closes most of the amateur→pro gap for free.
