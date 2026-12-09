---
name: beat-music-video
description: Make a beat-synced music video from a song - beat grid (numpy), downbeat cut plan, Google Flow Omni clips (one image each), HyperFrames 9:16 comp with beat kick, punch cuts, word-by-word lyrics and an end card. Use for "music video for <song>", "make a video to this track". beats.py, cuts.py and sfx_mix.py are MIT code from makevoid/motion-graphics-music-video-skill.
---

# Beat music video

Scripts: `scripts/` next to this file (beats.py, plan.py, build.py, template.html, cuts.py, sfx_mix.py).
Work folder: `<output-dir>/<song>/`. Captions and helpers come from the book-shorts kit in this repo (build.py looks
for `../../book-shorts/kit`, or set `BOOK_SHORTS_KIT`).

## 1. Song + timing (free)
- Song: a track the user owns or has a licence for (their own, Suno/Udio, ElevenLabs Music, a library track).
  `ffmpeg -i song.mp3 -ac 2 -ar 44100 -c:a pcm_s16le song.wav` (beats.py needs 16-bit wav).
- `python scripts/beats.py song.wav 30 > beats.json` -> bpm, every beat with bar_pos (0 = downbeat), strength, loudness.
- Lyrics: words.json `[{w,s,e}]` from faster-whisper (the book-shorts kit's words.py pattern, or any word-timestamp tool).
- Print lyric lines with times and mark the sections (intro, verse, chorus...).

## 2. Clips (Google Flow video is paid: confirm the list, prompts and cost with the user first)
- Send the user the clip list and prompts as text and wait for their go before generating. Test at 720p.
- Generate in the Google Flow web UI by hand, or with your own browser automation. One clip at a time.
- Make one still of the character in every scene first (9:16; Flow image models are a cheap or free way to iterate),
  and check every saved file is the new one, not an older download.
- Each clip = image-to-video (agent mode) with ONE image: `"Animate this image. <dance/action>, hits a steady beat of
  about N beats per second (<bpm> BPM) ... 10 seconds, one continuous shot. No music, no text."`
  Don't add a character sheet on top of a finished still: it confuses the agent.
- One clip per section; choruses can share two clips. Save them as `clips/clip-N.mp4`.

## 3. Cut plan
sections.json: `[{"t": 0, "clips": [1], "bars": 2}, {"t": 24.9, "clips": [4], "bars": 1}, ..., {"t": END, "end": true}]`
`python scripts/plan.py beats.json sections.json clips > cuts.json` - snaps sections to downbeats, cuts every `bars`
bars (1 for chorus energy, 2 for verses), lengths add up exactly to END (asserted), clips never re-timed.

## 4. Build + render
Put cover.jpg (end-card picture) and `fonts/` (Fraunces.ttf + Nunito.ttf from Google Fonts) in the work folder, then
`python scripts/build.py <output-dir>/<song> <project-dir> "LINE1" "LINE2" "<end line>" "<link line>" "<badge>" "word1,word2"`
`npx hyperframes@latest check` then `render --fps 30 --quality high -o renders/<name>-9x16.mp4` (foreground).
The template gives: kick pulse on every beat, hard punch (1.0/1.12) on same-clip cuts, flash on clip changes,
kit captions (y 1330, highlight words), bouncing title 0-4 s, end card in the last 3.4 s.
QA: ffprobe, -14..-16 LUFS, frame sheet every 2.5 s, then the `video-jury` skill (7+ on every score before it ships).
Optional SFX on hits: `sfx_mix.py` (levels relative to the music).
Post only where the user says.

## Also here
- `scripts/cuts.py <video>`: finds every cut in a reference video (feed it to reference-to-omni instead of reading sheets).

## Credit
beats.py, cuts.py and sfx_mix.py come from makevoid/motion-graphics-music-video-skill (MIT, see
`scripts/LICENSE-makevoid-MIT.txt`).
