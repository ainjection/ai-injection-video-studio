---
name: yt-remix
description: Take a YouTube URL and orchestrate a full source-matching remix — download, transcribe, classify style, rewrite in user voice, generate per-pose visuals, render with motion + word-synced captions, ship final MP4. Triggers on "/yt-remix <url>", "remix this YouTube", "rewrite this video", "make our version of <youtube link>".
---

# yt-remix · YouTube Remix Pipeline

A YouTube URL goes in → a finished remixed video comes out, matching the source's visual style (cartoon character, talking-head, kinetic typography, etc.), in the user's voice, with new assets and captions.

## Defaults

| Knob | Default |
|---|---|
| Output dir | `$YT_REMIX_ROOT/<slug>/` (default `./yt-remix/<slug>/`; keep media on a data drive with room) |
| Voice | edge-tts `en-GB-RyanNeural` (free Microsoft TTS, UK male) |
| Faithfulness | Same beats reworded — preserve fact density + beat order, change wording |
| Captions | Burned in always, word-synced via Whisper |
| Master mascot ref | Persist per project at `<dir>/mascot/master.png` + Higgsfield media_id |
| Resolution | Match source aspect (1920×1080 horizontal or 1080×1920 vertical — check before assuming) |

Override examples: `/yt-remix <url> --style=cartoon-explainer --voice=elevenlabs:<your-voice> --vertical`.

## The 7 phases + 3 sign-off gates

```
1. INGEST            ── auto
2. ANALYSE           ── auto
3. STYLE DETECT      ── auto, but show classification + ask if unsure
4. POSE PLAN         ── GATE 1 (sign off before any Higgsfield spend)
5. PROOF SCENE       ── GATE 2 (one scene rendered, sign off before batch)
6. BATCH GENERATE    ── auto (NSFW retries handled)
7. RENDER + SHIP     ── GATE 3 (final self-review before delivery)
```

Never auto-proceed across a gate. Higgsfield credits cost real money — every batch needs explicit "go".

### Phase 1 · Ingest

```bash
SLUG=<slug>
DIR="${YT_REMIX_ROOT:-./yt-remix}/$SLUG"
mkdir -p "$DIR"/{source,audio,scenes,plan,word_align,fonts,voiceover,clips}

yt-dlp -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
  --merge-output-format mp4 \
  --write-auto-subs --sub-langs "en.*" --sub-format vtt --convert-subs srt \
  -o "$DIR/source/video.%(ext)s" "$URL"

ffmpeg -i "$DIR/source/video.mp4" -ar 16000 -ac 1 -vn "$DIR/audio/audio.wav" -y
yt-dlp --dump-single-json --no-download "$URL" > "$DIR/source/meta.json"

# Download Caveat font (hand-drawn marker) — used by cartoon-explainer style.
[ -f "$DIR/fonts/Caveat.ttf" ] || \
  curl -sL "https://github.com/google/fonts/raw/main/ofl/caveat/Caveat%5Bwght%5D.ttf" \
    -o "$DIR/fonts/Caveat.ttf"
```

Probe source dims + duration for `meta.json` enrichment.

### Phase 2 · Analyse

- Read `meta.json` (title, channel, duration, upload_date)
- Parse `captions.srt` (or fall back to `ffmpeg -af whisper` if no auto-captions)
- Scene-detect via `ffmpeg -vf "select='gt(scene,0.20)',showinfo"` → count cuts per minute. This is the **pacing signal** — feeds into render recipe.
- Sample 6 evenly-distributed keyframes to `plan/keyframes/`
- Read the keyframes to understand the visual style of the source
- Write `plan/digest.md` with: title · channel · duration · thesis · audience · narrative arc · signature visual style · key claims · what NOT to copy

### Phase 3 · Style detection

Classify source into one of these style classes by reading the keyframes:

| Class | Tells | Recipe ref |
|---|---|---|
| `cartoon-explainer` | Single illustrated character, white background, hand-drawn captions, ~5s cuts | [reference/cartoon-explainer.md](reference/cartoon-explainer.md) — **LOCKED, proven 2026-05-12** |
| `talking-head-broll` | Person on camera with B-roll cutaways, kinetic captions | [reference/talking-head-broll.md](reference/talking-head-broll.md) — STUB, needs first-source validation |
| `kinetic-typography` | No people, big animated text + motion graphics on bold backgrounds | [reference/kinetic-typography.md](reference/kinetic-typography.md) — **LOCKED, proven 2026-05-19** |
| `vlog-handheld` | First-person camera, location-cuts, casual captions | [reference/vlog-handheld.md](reference/vlog-handheld.md) — STUB |

If detection is ambiguous, surface the candidates + 2 keyframes to the user and ask which.

### Phase 4 · Pose plan — **GATE 1**

Per the matched style's recipe doc, write the per-scene pose/visual storyboard to `plan/scenes.json`. Each scene gets:
- timestamp range
- original transcript text (from captions)
- rewrite in user voice (preserving fact density, swapping creator-specific phrasing for the user's voice)
- visual plan: list of pose prompts, one per ~3s cut (cartoon-explainer) or per-style equivalent
- caption beats: word-synced from Whisper output (see Phase 5 prep)

Render a `plan/dry-run.html` summarising scenes + estimated Higgsfield gen count + credit estimate.

**STOP** here. Show the dry-run to the user. Wait for an explicit "go".

### Phase 5 · Proof scene

When user signs off the dry-run:
- Generate the master mascot (one Higgsfield gen at high quality, white background, character + style locked).
- Upload to Higgsfield → get media_id, save to `mascot/master.png` + `mascot/media_id.txt`.
- Run Whisper with word-level timestamps on all VO files → save `word_align/scene_NN.json` per scene.
- Pick ONE proof scene (usually scene 02 — the first content-heavy beat). Fire its poses (~8 gens) using the master mascot as `medias[].role=image` ref.
- Render the proof scene end-to-end (using the style's render recipe — for cartoon-explainer that's [reference/cartoon-explainer.md](reference/cartoon-explainer.md)).
- Self-review: extract 6+ frames spaced through the scene, view them, confirm character consistency + caption placement + pace.

**STOP**. Show the proof to the user. Wait for an explicit "go".

### Phase 6 · Batch generate

When user signs off the proof:
- Fire all remaining pose gens in batches of 8 (Higgsfield Ultra concurrent cap).
- Handle NSFW retries automatically per [reference/nsfw-rewords.md](reference/nsfw-rewords.md) — common triggers: "hands on hips" + "feet planted", "cross-legged", "eyes closed", "lying down". Reword on detection, retry once.
- Download each completed gen to `scenes/scene_NN_<pose_label>.png`.

### Phase 7 · Render + ship — **GATE 3**

- Render each scene using the per-style recipe (single ffmpeg invocation per scene, no nested encodes — produces ~1-2 MB clips not 300 MB).
- Concat all scenes → `final.mp4`.
- **Self-review before shipping**: extract frames per scene, view them, fix any caption/character issues. Don't deliver and hope.
- Deliver to the user with a note summarising scene count, duration, style.

## Hard rules

1. **Self-review with frames is necessary but not sufficient.** Frames look fine when motion is dead — also check cut-count vs source (per [reference/cartoon-explainer.md](reference/cartoon-explainer.md) the target is ~one cut per 3s for cartoon-explainer; other styles have their own targets). If cuts/min is far below source's, the video will feel slow even when each frame is correct.
2. **Keep media on a data drive with room**, not the system drive.
3. **Never skip the gates.** Before any paid generation, send the user the prompt and the cost and wait for an explicit go.
4. **Render HyperFrames on CPU (no --gpu)** unless you have tested GPU rendering on your machine.
5. **Caption position rule:** bottom-anchored by default. Top placement collides with raised arms in cartoon-character poses.

## Workflow checklist

1. Parse URL + overrides; create folder structure
2. yt-dlp + ffmpeg + meta probe
3. Captions OR whisper transcribe
4. Scene-detect + sample keyframes
5. Read keyframes + scenes.json → digest.md
6. Classify style → pick recipe
7. Per-scene rewrite + pose plan → scenes.json + dry-run.html
8. **GATE 1** — show dry-run, wait for go
9. Gen master mascot + whisper word-align all VO
10. Fire 1 proof scene's poses + render proof
11. **GATE 2** — show proof, wait for go
12. Fire remaining 70+ pose gens in 8-concurrent batches; NSFW reword + retry as needed
13. Render all scenes per style recipe + concat
14. Self-review frames + cut-count
15. **GATE 3** — deliver final.mp4 to the user

## Reference index

- [reference/cartoon-explainer.md](reference/cartoon-explainer.md) — LOCKED recipe for single-character explainer style (Pele Explains-class videos)
- [reference/talking-head-broll.md](reference/talking-head-broll.md) — STUB
- [reference/kinetic-typography.md](reference/kinetic-typography.md) — LOCKED recipe for text-and-motion-graphics explainers
- [reference/vlog-handheld.md](reference/vlog-handheld.md) — STUB
- [reference/nsfw-rewords.md](reference/nsfw-rewords.md) — Known Higgsfield NSFW trigger phrases + safe rewrites
- [lib/ingest.sh](lib/ingest.sh) — Phase 1 helper
- [lib/render_scene.py](lib/render_scene.py) — Phase 7 single-scene render (the proven proof_scene02_v2 pattern, templated)
