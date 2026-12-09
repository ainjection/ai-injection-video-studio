---
name: reference-to-omni
description: Recreate a reference video (for example a Seedance clip and its prompt) in Google Flow Omni - beat map, screenshot keyframes, one agent start+end shot per beat, own music + timed SFX, side-by-side comparison. Use for "copy this video", "make this Seedance prompt in Flow/Omni", "recreate this". Flow video generation spends paid credits.
---

# Reference video -> Omni

Flow agent mode, start + end frame per shot. Builds on flow-start-end-frame-video (in this repo) for the click path.

## 1. Beat map (free, 5 min)
- Save the reference to `<project>/ref/original.mp4`. A prompt shared with a video is often cut off or covers only
  the first 10 s: the VIDEO is the truth. `ffprobe` the real duration.
- 1 fps labelled contact sheet (2 fps for fast action), read every frame, write the beats with times.
  `python ../beat-music-video/scripts/cuts.py original.mp4` lists the hard cuts.
- Split into shots of ~5-6 s (a 25-30 s film = 5 shots). Boundaries go where the action is readable, never on a
  motion-blurred frame, never on on-screen text. A hard cut in the original (match cut) = a shot boundary.

## 2. Keyframes = SCREENSHOTS of the reference
Do NOT generate keyframe stills: separate generations drift (different bike, shoes, street) and far-apart stills make
the agent insert its own jump cut. A screenshot of the reference at each boundary keeps everything consistent and is
quicker. Crop off badges/watermarks (e.g. an AIGC tag top-left: `crop=1680:945:120:135,scale=1920:1080`).
Write plan.json, then:
    python scripts/shots.py plan.json
It saves K1..Kn, a keys-sheet.jpg (LOOK at it: no blur, no text, badge gone) and one job file per shot (prompt, start
image, end image, settings) where shot N's end image = shot N+1's start image. Only generate a still if the user wants
a different character/face (then one image batch with a character sheet, and mirror a still if the match-cut direction
flips).

## 3. Generate (paid: show the user the shot list, prompts and credit cost, wait for their go)
One shot at a time, by hand in the Flow UI (agent mode: attach the start image, then the end image, paste the prompt)
or with your own Flow automation fed from the job files. Test at 720p.
Omni can offer a length setting that defaults longer (and costs more) than the shot needs: the prompt must state the
length ("one clip only, about N seconds"), and check Flow's credit quote before sending. Stop on the first failure.
- If Flow refuses an image upload twice (often a close face), nothing is spent. Tell the user and move on.
- No result after a few minutes: look at the Flow tab before resubmitting; never pay twice.
QA each clip: 2 fps sheet against the original's same section; the last frame must equal the next shot's first.
Watch it at play speed for morphing or warping toward the end frame (end frames can make clips morph);
a morphing clip is redone start-frame only with a hard cut.

## 4. Sound: kill Omni's audio, one track for the whole film
- One music track for the whole film (licensed, generated, or the user's own), matching the mood.
- Time the SFX from the 2 fps sheets as a cue list (whoosh, thud, clack, splash ... with times), then lay them over the
  music with `../beat-music-video/scripts/sfx_mix.py` (levels relative to the music).
- Music at 0.5 or more of the mix, loudnorm -15 LUFS.

## 5. Assemble
concat FILTER, video only from the clips, audio from the score:
`-filter_complex "[0:v][1:v]...concat=n=N:v=1:a=0[v];[N:a]loudnorm=I=-15:TP=-1.5:LRA=11[ao]"`,
`-c:v libx264 -crf 18 -profile:v high -level:v 4.1 -pix_fmt yuv420p -movflags +faststart`.
A join that doesn't match exactly: xfade 0.1-0.3 s. Verify: ffprobe, frames around every join, loudness.

## 6. Optional side-by-side
A 9:16 comparison: original top, the recreation bottom, both muted over the new score, a VS badge, a headline and an
end card (HyperFrames works well; re-encode clips with `-g 30` so the renderer can seek). ALWAYS credit
"ORIGINAL by @creator" on the video and in the post text. Post only where the user says.
