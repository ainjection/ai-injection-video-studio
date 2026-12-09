# Style recipe · cartoon-explainer (LOCKED 2026-05-12)

Proven on the Pele Explains "Signs You Have a Healthy Body" test (`https://www.youtube.com/watch?v=gGzR_zI7E3E`). The 8-poses-per-scene 3-second-cut rhythm was signed off on that test. Use this recipe for any source that matches the tells below.

## Tells (use these to detect the class in Phase 3)

- Single illustrated/cartoon character on a white or near-white background
- Hand-drawn marker-style captions appearing in sync with VO
- Character changes pose every ~3-5 seconds
- Often one signature colour for the character (yellow, blue, green)
- No live-action footage, no b-roll, no talking head

## Master mascot (Phase 5 prep)

Generate ONE master character at the very start. The character defines the whole project's visual identity. Use Higgsfield `gpt_image_2` with:

- Resolution `2k`, quality `high`, aspect `16:9` (or match source aspect if vertical)
- Prompt template: `"A friendly cartoon character with [bold-colour] round body and round head, round black-rimmed glasses, [colour] hair tuft. Standing facing the camera, full body visible, friendly smile, hands relaxed at sides. Pure white background, thick black outline strokes, vintage children's book illustration style, no shadows, no text, no logo."`
- Save to `<dir>/mascot/master.png`
- Upload via `mcp__higgsfield__media_upload` + `media_confirm` → save the returned `media_id` to `<dir>/mascot/media_id.txt`
- Use this `media_id` as `medias[].role=image` on **every** subsequent pose gen — character integrity holds across 80+ gens with no drift

## Pose-plan rules (Phase 4)

- **~1 pose per 3 seconds** of scene VO. 24s scene → 8 poses; 21s scene → 7 poses; etc.
- Each pose = one Higgsfield gen using the master mascot ref.
- Prompt template: `"Same friendly [colour] cartoon character as the reference image — round body, round head, round black-rimmed glasses, [colour] hair tuft. This time the character is [SPECIFIC POSE+PROP+EXPRESSION]. Pure white background, thick black outline strokes, vintage children's book illustration style, no shadows, no text, no logo, 16:9 wide composition."`
- Pose semantics should match the spoken phrase at that cut window (yawning when VO says "wake up", stretching when "circadian", etc.).
- Include relevant cartoon props when the VO mentions them (alarm clock, sun, brain, clock, plate, pillow with Zzz, lotus flowers, thumbs-up, big number sticker).
- Avoid NSFW trigger phrases (see [nsfw-rewords.md](nsfw-rewords.md)).

## Render settings (Phase 7)

**Single ffmpeg invocation per scene** with full filtergraph — never render sub-clips then concat (produces 300 MB per scene bloat).

**Canvas**: 1920×1080 white background (or match source aspect).

**Per-pose stream**:
```
[i:v]scale=1600:-1:flags=lanczos[pi]
```

**Overlay chain** — for each pose i with [t_in, t_out]:
```
[prev][pi]overlay=x='(W-w)/2 + 4*sin(2*PI*0.4*t)':y='(H-h)/2 - 60 + 6*sin(2*PI*0.5*t)':enable='between(t,T_IN,T_OUT)'[vi]
```
The `-60` shifts character up to leave room for bottom captions. The two sin terms give subtle bob.

**Encoding**: `-c:v libx264 -pix_fmt yuv420p -r 30 -crf 22 -preset veryfast -tune stillimage -c:a aac -b:a 192k -shortest`

Output: ~1-2 MB per 25s scene.

## Caption settings (ASS subtitles)

Font: **Caveat** (Google Fonts). Download to `<dir>/fonts/Caveat.ttf` in Phase 1:
```
curl -sL "https://github.com/google/fonts/raw/main/ofl/caveat/Caveat%5Bwght%5D.ttf" -o "<dir>/fonts/Caveat.ttf"
```

ASS style — bottom-anchored (Alignment=2), MarginV=60:
```
Style: Bot,Caveat,200,&H00111111,&H00FFFFFF,&H00FFFFFF,&H66000000,-1,0,0,0,100,100,0,0,1,10,0,2,40,40,60,1
```

Caption pop animation (snappier for 3s cuts):
```
{\fad(80,140)\fscx60\fscy60\t(0,140,\fscx110\fscy110)\t(140,220,\fscx100\fscy100)\frzROT}TEXT
```
where ROT = ±3 (slight randomised rotation per line for hand-drawn feel).

**One caption per pose-cut window.** Text is a short ALL-CAPS punchy phrase derived from the spoken phrase at that beat (e.g. "WAKE UP", "NOT 5 SNOOZES", "CORTISOL ON CUE", "FEET ON THE FLOOR"). Time the in/out within the pose window with ~200-300ms breathing room at each edge.

## ffmpeg gotchas (Windows)

- `subtitles=fontsdir=C:/...` (an absolute Windows path) fails with "No option name near" because the colon in the Windows drive letter clashes with ffmpeg's filter syntax.
- **Fix**: use a relative path (`fontsdir=fonts`) and pass `cwd=PROJECT_DIR` to subprocess.

## Sign-off cadence

- Gate 1 (dry-run): show planned poses per scene + total credit estimate (~2 credits per `gpt_image_2` `high` gen)
- Gate 2 (proof scene): render scene 2 only (~8 poses, ~16 credits), extract 6 review frames, ship as MP4 with caption summarising poses + cut rhythm
- Gate 3 (final): self-review final MP4 frames + check cut count matches plan, then ship

## Reference build artifacts (from the proven test)

Project folder: `$YT_REMIX_ROOT/<slug>/`
- `scenes/scene_NN_<pose>.png` — 16 character pose images
- `voiceover/scene_NN.mp3` — 12 edge-tts VO files
- `word_align/scene_NN.json` — Whisper word-level timestamps
- `clips/scene_02.mp4` — the locked proof (24.86s, 8 cuts, 1.6 MB)
- `mascot/` — master mascot reference image + media_id
