# Vertical reel render recipe (LOCKED)

The proven, approved recipe. Renders 1080×1920 vertical reel from the PDF deck pages + per-slide edge-tts voiceover.

## Canvas

- 1080×1920 vertical
- Background: `#0a0e1a` deep navy
- Top band: 0-200px solid `#0a0e1a` with "AI INJECTION" in Caveat font, 80pt, cyan `#00d4ff`, centered
- Middle: slide PNG scaled to 1080 width, vertically centered with `y = (1080 - slide_height) / 2 - 60`
- Bottom band: from `y=1620` to `y=1920` solid `#0a0e1a` with chalk caption (Caveat, 90pt, cyan)

## Per-scene motion

Subtle bob on the slide overlay — eye-stable, no rotation:
```
overlay=x='(W-w)/2 + 4*sin(2*PI*0.4*t)':y='(H-h)/2 - 60 + 8*sin(2*PI*0.5*t)'
```
Phase offset per scene: `phase = scene_id * 0.5` to differentiate adjacent same-style scenes.

## Caption animation (ASS subtitles)

Bottom-anchored chalk-style cyan, snappy pop-in:
```
{\fad(80,140)\fscx60\fscy60\t(0,140,\fscx110\fscy110)\t(140,220,\fscx100\fscy100)\frzROT}<TEXT>
```
where ROT = ±2 (alternating slight rotation per scene for hand-drawn feel).

Style line:
```
Style: Cap,Caveat,90,&H00ffd400,&H00FFFFFF,&H00111111,&H66000000,-1,0,0,0,100,100,0,0,1,6,0,2,40,40,240,1
```
- Fontsize 90, Caveat, cyan primary, navy outline
- Alignment 2 = bottom-center
- MarginV 240 = lifts the text up out of phone-UI safe zone

## ffmpeg per-scene command

Single ffmpeg invocation per scene. Inputs:
1. lavfi `color=c=#0a0e1a:s=1080x1920:r=30:d=<dur>` — canvas
2. `-loop 1 -t <dur> -i slide_NN.png` — slide
3. `-i vo_NN.mp3` — voiceover

Filter:
```
[0:v]drawbox=x=0:y=0:w=1080:h=200:color=#0a0e1a:t=fill,
drawtext=fontfile=fonts/Caveat.ttf:text='AI INJECTION':x=(w-tw)/2:y=80:fontsize=80:fontcolor=#00d4ff,
drawbox=x=0:y=1620:w=1080:h=300:color=#0a0e1a:t=fill[bg];
[1:v]scale=1080:-1:flags=lanczos[slide];
[bg][slide]overlay=x='(W-w)/2':y='(H-h)/2 - 60 + 8*sin(2*PI*0.5*t)'[v0];
[v0]subtitles=filename=_scene_NN.ass:fontsdir=fonts[vout]
```

Encoding:
```
-c:v libx264 -pix_fmt yuv420p -r 30 -crf 22 -preset veryfast -tune stillimage \
-c:a aac -b:a 192k -shortest
```

## ffmpeg gotcha (Windows)

`subtitles=fontsdir=<drive>:/...` (an absolute Windows path) fails with "No option name near" because Windows drive-letter colon clashes with filter syntax. **Fix**: use relative path `fontsdir=fonts` and pass `cwd=PROJECT_DIR` to subprocess.

## Concat

After all 10 scenes render, concat with frame-copy:
```
ffmpeg -f concat -safe 0 -i _concat.txt -c copy final.mp4
```

## Audio rules

- **Never re-slice audio across multiple segments.** Each scene has its OWN edge-tts MP3, used as-is. No `-ss t0 -t dur` extraction from a longer audio file.
- **Never mix in NotebookLM's voice-over.** Our slides need our own narration written to match them.
- This rule prevents the AAC frame-boundary glitches that killed the v3 mashup.

## VO script rules

Per slide:
- 1-3 short sentences
- Total ~6-10 seconds of speech
- Punchy, conversational UK English
- NO corporate jargon ("synergy", "leverage", "robust", "ecosystem")
- Match the slide's content — don't drift onto a different topic

Generate:
```bash
python -m edge_tts -v en-GB-RyanNeural -t "<script line>" --write-media scene_NN.mp3
```

## File sizes

Each 8-15s vertical scene ≈ 0.3-0.6 MB. Full 10-scene reel ≈ 3-6 MB. Small enough for chat apps and ideal for Blotato cross-platform upload.

## Proven

Approved as the PDF-to-vertical-reel pipeline while the mashup was rejected. This recipe IS the working pipeline.
