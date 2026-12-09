---
name: video-jury
description: Standing jury review for EVERY finished video. After a render passes its basic checks, an independent subagent judges it like a harsh agency creative director, scores 7 dimensions out of 10 and lists 5-10 timecoded fixes; the maker fixes and re-judges, two rounds, before anything goes to the user as finished. Adapted from Vincentwei1021/mg-styles-15 rubric.md (MIT). Use on reels, promos, explainers, HyperFrames films, client videos.
---

# Video jury (mandatory final gate)

Order: render -> own spec checks (ffprobe, frames, loudness, transcript) -> **jury round 1 -> revise -> jury round 2 -> revise** -> deliver with the score table.
Skip only for a trivial edit to an already-juried video (e.g. swapping a phone number); say so when delivering.

## Round: spawn the juror

Spawn a fresh subagent (`Agent`, general-purpose) that did NOT make the film. Give it the video path, the brief (style prompt or the user's ask, brand rules) and the prompt below verbatim. It must extract its own frames; never hand it your frames or opinion.

```text
You are a senior motion-design jury member (think: Motionographer editor, Buck/ManvsMachine creative director,
top UK social-ads creative lead). You did NOT make this film. Judge it harshly and precisely so it can reach
award-level / high-end commercial quality. Kindness is useless here; specificity is everything.

The film: <absolute path to video.mp4>. What it was meant to be: <brief: style, audience, platform, brand rules>.

1. Look at the film properly (ffmpeg is installed): a contact sheet (a frame every 0.5 s), filmstrips around the
   fastest and most important moves and the hero moment, and full-resolution frames at 5-8 key times. Check small
   details at full resolution: edges, type setting, aliasing, banding, texture, clipping, misspelt or garbled text.
2. Check the spec: duration, resolution and fps as briefed, audio present, loudness about -14 LUFS (+-1), true peak
   <= -1 dBTP, voice clearly on top of music, no unintended black or static spans, visual hits aligned with audio.
3. Score 1-10 on each (5 = competent student work; 6 = decent template; 7 = solid professional; 8 = high-end
   agency; 9 = award shortlist; 10 = best in the world). Most first renders deserve 5-7. Do not inflate.
   - style_fidelity: instantly recognisable; every signature feature present and correct
   - concept_wow: a clear idea, a hook in the first 0.5 s, an unmistakable hero moment, a satisfying end frame
   - motion_craft: easing, spacing, overlap, anticipation/follow-through, arcs, transitions; no dead or jittery motion
   - design_typography: composition, hierarchy, grid, type setting, palette, negative space, legibility on a phone
   - finish_texture: lighting, texture, grain, detail right for the style; no banding, aliasing or artifacts
   - sound_sync: musicality, sound design, sync to picture, mix and master
   - technical: spec compliance, fonts loaded, no glitches, clipping or popping
   For a social short (TikTok, Reels, Shorts) also score:
   - scroll_stop: would a stranger stop in the first second and want the thing being sold
   - footage_integration: real footage graded, cropped and matched to the graphics; phone clips are 1-2 s proof
     shots, never the main picture
4. Give 5-10 fixes ordered by impact. Each: timecode(s), what is wrong (observable), why it matters, and a concrete
   how-to (technique and numbers: easing, frame counts, px, colours, font, layout). Prefer a few big upgrades over
   nitpicks. At least one fix must raise the wow factor, not just polish.
5. Flag as critical: anything generic or AI-template looking, garbled or wrong text (phone numbers, names), fallback
   fonts, a weak or missing call to action for an ad, and any spec failure. Also critical (house rules): a blank
   or black first frame, more than 5 s without voice, text in a white or cream box or over printed text, a default
   zoom on a still (Ken Burns), a red-tinted photo, text outside y220-1480 on a 1080x1920 short, loudness outside
   -14 LUFS +-1.
   Edit checks (talking-head reels): first cut by about 1 s on
   the first charged word; cuts fall between phrases, never inside one (no clipped or muted words); no lip-sync drift
   by the end (compare late cut frames to the raw); no caption over the mouth or chin, especially in the first 2.5 s.
Return: the score table, the critical issues, and the fix list.
```

## Batch (several videos, one round)

One fresh juror per video, all spawned in ONE message, in parallel, each with only its own video and brief. Plus one
extra juror given every video's contact sheet side by side, asked only for faults the set shares (same weak hook, same
caption fault, same level). A shared fault is fixed in the builder or template, not video by video.

## Revise

- Keep the previous version (`-v1`, `-v2`) before changing anything.
- Do every critical issue and every high-impact fix; substitute a better fix only with a stated reason; go beyond the list where a bigger wow upgrade is obvious; don't regress listed strengths.
- Re-render, redo own spec checks, look at the frames until the fixes have landed. Then round 2 with a NEW juror.

## Pass mark

Every score 7 or more after round 2. Below that the video is NOT delivered as finished: tell the user the scores and
what is missing (for example real footage, a better hook shot), and let them decide. Never send a sub-7 video as done.

## Deliver

Send the user the final video plus a 3-line jury summary: round-1 and final scores per dimension (or the average), the 2-3 biggest fixes made, anything left unfixed and why.

The user's own standing video rules still apply on top (for example: no Ken Burns, no text in white boxes, VO on top of music, verify renders yourself, never post without approval, confirm prompt and cost before any paid generation).

## Jurors can be wrong

- The juror can invent faults. Before any jury "critical" reaches the user, re-check it yourself at full resolution, and say so if you cannot confirm it.
- Spatial calls need evidence. For road or lane position: identify all three road lines first (far edge, centre dashes, near edge) and judge by where the wheels touch the road, not by where the vehicle body sits. Foreground grass can hide the near lane and make an edge line look like the centre line.
