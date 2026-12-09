---
name: kling4-higgsfield
description: How to use Kling 4.0 on Higgsfield (MCP model id kling4_0) - modes, settings, costs, what it is good and bad at, and how to prompt it. Use whenever a video job might run on Kling 4.0, when choosing between Kling 4.0, Kling 3.0 and Seedance 2.5, or when the user says "Kling 4", "cling 4". Built from the JSFILMZ YouTube review "Is Kling 4.0 Good Enough in 2026?", Higgsfield's pricing blog and a third-party kling-skill (prompting section), plus our own tests in the PROVEN half.
---

# Kling 4.0 on Higgsfield

Two halves: PROVEN BY US (trust it) and UNTESTED BY US (from Higgsfield's blog, one reviewer and a third-party skill:
check before relying on it). Copying an existing video with it: edit the original frames into new start pictures, then image-to-video (see below).

## PROVEN BY US (two short test films: a chained long take and a single-shot copy)
- `generate_video_batch`, model `kling4_0`, `mode: image-to-video`, `resolution: 720p`, `aspect_ratio: 9:16`, medias role
  `start_image` = the picture's job id. Output 716x1280, 24 fps, with sound.
- Measured cost on the Plus plan: 2.25 credits per second at 720p (3 s 6.75, 4 s 9, 5 s 11.25, 6 s 13.5). 63 s = 141.75.
- Max 6 running at once: submit in sixes and top up as slots free. Each clip took 3 to 6 minutes.
- Prompt that worked: settings line, "one continuous take, no cuts", locked camera, "EXACTLY 1 woman and 1 man", what the
  bystander does the whole time, wardrobe lock "as the start image", then timed beats ending "passes close by the lens and
  exits on the frame-right side". It followed gestures to the second (salute, hat, sunglasses lowered, kiss, heart hands).
- It walks faster than written: a subject asked to pass the lens at 2.3 s was gone by about 2 s. Leave slack before the cut.
- `end_image` works with `start_image` in image-to-video: a 3 s clip from picture A to picture B landed exactly on B,
  so a clip can be made to END on the first frame of the next clip. Use it to join an opening to a long take with no cut.
- Chaining: 10-14 s clips each started from the last frame of the one before (ffmpeg -sseof -0.08) joined invisibly over 5 parts,
  3-4 people per clip, each named in the CHARACTER LOCK with WHILE for overlaps. Render time about 8-10 minutes per 10-14 s clip.
- CHAINING DRIFTS (scored 5.4/10 by an independent review): over five chained clips the driver lost his tie, then became an older
  man, the van changed wheels then model, and garbled lettering grew on a jet engine. 2-frames-a-second contact strips at 150-230 px missed
  all of it. So: put a WORLD LOCK in every chained prompt (same van and wheels, driver's face, tie, blank unmarked surfaces, 'no lettering
  anywhere'), check every clip's FIRST and LAST frame at full size against clip 1 before chaining on, and re-anchor from an edited
  original frame every second clip instead of chaining more than two deep. Kling audio is 96 kHz and steps in level at joins: resample
  to 48 kHz, crossfade 200 ms, one ambience bed, then loudnorm two-pass to -14 LUFS.
- `reference-to-video` with one image + one video reference: one 4 s test (copying an existing clip) matched the original's movement,
  11 credits. One test only.
- Building the start pictures: edit the original frame (swap the people) with an image-edit model, then use it as `start_image`.

Standing rules: before any paid generation, send the user the prompt and the cost and wait for an explicit go; test at 720p; review every finished video critically (ideally with an independent reviewer) before calling it done.

# UNTESTED BY US (below this line: blog, one review, a third-party skill)

## When to pick it
| Job | Pick | Why |
|---|---|---|
| Cheap volume image-to-video, moody or dark scenes, rain/tears/skin, 15-30 s single shots | **Kling 4.0** | about 1/5 the price of Seedance 2.5, up to 30 s |
| Action, fights, physical interaction, hero shots that must look like film | **Seedance 2.5** | reviewer: Kling 4.0 "absolutely not" better; Seedance wins on action and film look |
| Short clips under 15 s on the tightest budget | Kling 3.0 | slightly cheaper still, but 4.0 is a clear upgrade |

## Cost (credits, Plus plan; verify with get_cost before quoting)
- Kling 4.0, 720p: 5 s = 13.75, 30 s = 82.5 (Higgsfield blog table); the reviewer's screen showed 67.5 at 30 s / 720p and 97.5 at 30 s / 1080p. The same blog's FAQ says 25 per 5 s, so confirm live.
- Seedance 2.5, 720p: 5 s = 35, 30 s = 210. Kling 3.0, 720p: 5 s = 10.
- Failed generations are refunded.
- More reference inputs can raise the price.

## MCP call shape
`generate_video` model `kling4_0`, params:
- `mode`: `text-to-video` | `image-to-video` | `reference-to-video` | `video-edit`
- `resolution`: `720p` (default here; the model default is 1080p, so always set it)
- `duration`: 3-30
- `aspect_ratio`: auto, 21:9, 16:9, 9:16 or 1:1
- `medias` roles: start_image, end_image, image_references, video_references
- `kling_element_ids`: up to 7
- There is no sound switch. It always generates audio. Strip or replace the audio in the edit if needed.
- Preflight cost with `get_cost: true`. If a spend-guard hook blocks it, ask the user.

## Modes (web UI: Video > Create Video > Kling 4.0, three tabs)
1. **References** (Omni): up to 10 images + 5 videos (videos 30 s in total); use @ in the prompt to point at each one. Text-to-video is the same tab with nothing attached.
2. **Frames**: up to 10 keyframes, and the first one is the start frame. Aspect ratio follows the image.
3. **Edit video**: one main clip plus references. It FAILED every time in the review (credits refunded), so treat it as unreliable until we prove it.

## Prompting
Paraphrased from a third-party "kling-skill" built on Kling's official 4.0 User Guide (14 Oct 2026). Its claims are unverified by us.

### Skeleton (Kling's own order)
```
ASSET ROLES (only when there are uploads)
@Image1: [role, e.g. preserve the character's face and wardrobe]
@Video1: [role, e.g. follow this camera path]

OVERALL SETTINGS
[duration] [aspect] [resolution], [genre], [look: capture style, grade, lens], [multi-shot or one continuous take]

SCENE CONTEXT
EXACTLY [N] UNIQUE CHARACTERS ACROSS THE VIDEO. NO DUPLICATES.
[setting, time of day, weather, atmosphere]
CHARACTER LOCK: [per character: age, build, skin, hair, 1-2 marks, full wardrobe with colours and materials. Hero props stay the same size and design.]

SEQUENCE OF EVENTS
0-3 s: [shot size, one camera move] [observable action, light, texture]
3-8 s: ...
[last beat] to end: [held final frame]

AUDIO
[stereo ambience with panning, 2-4 concrete sounds per beat, quoted dialogue with speaker/accent/tone, or "No dialogue."] No subtitles. No background music.
```
Tiers: Quick 40-90 words (model fills gaps); Standard 200-400 (default); Long-form 450-900 for 25-30 s (add LOCATION MAP, FIRST FRAME AND SPATIAL BLOCKING, OPTICS, CAMERA, ACTION TIMING, PHYSICS, LIGHTING).

### Mode templates
- **Frames (keyframes, up to 10):** one line per keyframe in image order, only where something visibly changes: `0-3 sec | Keyframe 1: [what the frame shows and how motion leaves it]. Strictly match Image 1.` Images only; never combine with references.
- **References (Omni):** tags follow upload order (@Image1, @Image2, @Video1) and renumber if one is removed. Give every upload a job (identity, wardrobe, product, location, camera path, pacing, voice). Several scene images: add "Scene references are sequential, not a collage."
- **Edit:** `Edit @Video1: [change X to Y]. Keep everything else unchanged, including the background, other subjects, camera movement, lighting, composition and video duration.` Never write "Reference @Video1" for an edit (read as a new generation). Removing an object: add "Seamlessly reconstruct the areas previously obscured, with natural, consistent details and no visible artifacts." (Edit failed every time in the JSFILMZ review: unproven.)
- **Creative Recreation (copy a viral clip, our main use):** `Replace the element in @Video1 with the element from @Image1. Keep everything else unchanged, including the background composition, camera movements, lighting, shadows, audio and video duration. Match the original element's position, scale, movements and trajectory.`

### Craft rules
- Say what to see, not what to avoid: Kling warns negatives raise errors. Only negatives allowed: "No subtitles.", "No background music.", "No dialogue.". Turn other exclusions into locks ("exactly 1 dragon", "same wardrobe in every frame").
- Open with the exact character count; repeat CHARACTER LOCK details whenever the character appears.
- Action: describe the first frame and geography (who is where, left/right, near/far) before anything moves.
- Observable behaviour only ("her jaw tightens and she steps back", not "she feels afraid"). One camera verb per shot, paired with a lens (24 mm scale, 35 mm handheld, 50 mm neutral, 85 mm faces, macro inserts).
- Contact physics and capture fingerprints kill the AI look: footfalls, cloth drag, grip before motion; film stock or phone footage, handheld jitter, grain, halation.
- Story shape: hook in 2 s, escalation, peak at 65-75% (slow motion or speed ramp), held final frame. Cause before consequence.
- Timestamps cover the whole duration, no gaps: 10 s = 2-3 beats, 15 s = 3-5, 30 s = 6-9.
- Multi-shot is on by default; for one take write "one continuous take, no cuts" (and switch multi-shot off in the web UI).
- Put every big acting moment at its exact second and state it plainly and early: it underplays emotion (a scripted breakdown never happened in the JSFILMZ test).
- Whatever is in the reference image comes back (gloves removed in the prompt reappeared). Remove unwanted props from the image itself.
- Image-to-video: 720p is enough; lighting comes from the image.
- Known quirks to write around: unrequested music, unwanted cuts, invented details (an extra jacket), soft detail in wide shots.
- Rerun discipline: change one variable per rerun (wording, one reference, duration or aspect). Keep one test prompt per job type for fair comparisons.

### Final check before showing the user
Mode matches the uploads; every upload tagged in order with a role; character count + lock present in every beat; timestamps cover the full duration; one camera verb per shot; first frame described for action; only the allowed negatives; settings line (mode, duration, aspect, 720p) and the cost; prompt under 9,000 characters; storyboard preview sheet made and read; then show the prompt and cost and wait for an explicit go.

### Disputed: what Kling 4.0 is best at
JSFILMZ review: Seedance 2.5 wins action and film look; Kling 4.0 fine for mood, rain, skin. The kling-skill says the reverse (Kling strongest at action and keeping the target in frame; Seedance steadier on mood and skin). Neither is our test. Settle it with one same-prompt shot on both before relying on either.

## Known weaknesses
- The look is very sharp and vivid, "soap opera" or TV-in-a-shop, less filmic. Grade it down (contrast and saturation) or add grain in the edit.
- Sound is weak in busy scenes with lots of noises. Plan our own sound design and VO.
- Objects handed between people morph. Avoid hand-offs, or cut on them.
- Some physics are odd (rain spraying off the shoulders in one direction).
- Fights are better than Kling 3.0, but some punches look wrong.

## Still unproven
- Video edit mode and "Creative Recreation" (replace an element in a source video): never run by us; the edit mode failed
  every time in the JSFILMZ review.
- Clips over 14 s, more than one video reference, `kling_element_ids`, 1080p.
- The price table above is from the blog; our measured price is in the PROVEN half.
When one of these is tried, move it up into PROVEN with the date, the film and the cost.
