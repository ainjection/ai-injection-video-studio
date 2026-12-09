---
name: viral-reel-editor
description: >
  Turn a raw talking-head clip into a viral short-form reel (creator-business style),
  fully automatic from the transcript. Cuts filler, cinematic grade, 9:16 reframe, word-by-word
  keyword-highlight captions, hook title, floating liquid-glass b-roll panels, Playwright
  auto-screenshots of tools/sites mentioned, and green-screen character walk-ins on cue.
  All local (ffmpeg + PIL + faster-whisper + rembg + Playwright).
  Triggers: "edit this into a reel", "make a reel", "viral edit", a raw facecam clip.
---

# Viral Reel Editor

One command: drop a raw clip → finished 9:16 reel. The whole edit is driven by the transcript so the
edits land on the words. The user's role = record + give taste feedback; the skill does the creative work.

## Setup (assets not bundled)
- Font: download **Baloo 2** from Google Fonts (SIL Open Font License) and put `Baloo2.ttf` in this
  skill's `scripts/` folder (used for PIL-rendered text). The example ASS uses Arial Black; swap in Baloo 2 if you prefer.
- SFX: supply your own `whoosh.wav` in `scripts/` (or synthesise one, see step 8).

## The retention principle (from studying the reference)
High-retention reels = a fresh visual roughly **every 0.8–2s** + captions running non-stop. The talking
head is just the spine; the screen constantly changes (b-roll, character cameos, kinetic text). Never let
it sit. NO slow Ken-Burns zoom — motion comes from cuts, panels, text, characters.

## Pipeline (all local; verify every render yourself before sending)
### 1. Transcribe (word-level)
Use local **faster-whisper**: `ffmpeg -i v.mp4 -vn -ac 1 -ar 16000
audio.wav`, then `WhisperModel("small.en","cpu","int8").transcribe(wav, word_timestamps=True,
vad_filter=True)` → JSON {words:[{word,start,end}]}. Roughly 90s for 3.5min of audio on a mid-range CPU.

### 2. Cut to the strongest ~30s
Read the transcript, pick the best lines (hook + value), drop filler/"you can't see that"/mouse-fumble
asides. Extract segments (`-ss`/`-t`), 30ms `afade` at each boundary, concat. Track the segment offsets
(src_start, src_end, out_offset) — you need them to remap word times to the OUTPUT timeline for captions
and b-roll triggers.

### 3. Cinematic grade + 9:16 reframe (one filter, applied per segment)
Tighter crop to lift the face (remove headroom), warm + brighten (webcams are dim/cold), kill green cast:
`crop=560:996:764:80,scale=1080:1920:flags=lanczos,eq=gamma=1.15:contrast=1.07:brightness=0.05:
saturation=1.16,colorbalance=rm=0.09:gm=-0.07:bm=-0.03:rh=0.05:gh=-0.03:bh=-0.04:rs=0.04:gs=-0.05,
curves=r='0/0.02 0.5/0.56 1/1':b='0/0 0.5/0.45 1/0.97',unsharp=5:5:0.6,vignette=PI/6.5`
(tune crop x/y per subject; `gm` negative kills cheap-webcam green).

### 4. Captions — word-by-word with KEYWORD HIGHLIGHTING (the #1 signature)
Build an **ASS** from word timestamps (remapped to output timeline), chunks ≤3 words (break on >0.45s
gap). Style: **Arial Black ~100px bold, outline 9, `\an5 \pos(540,1300)`**, per-word
`{\c&H0033B5FF&}`(orange BGR) for KEYWORDS else white, pop `\fad(70,50)\t(0,110,\fscx110\fscy110)`.
Top hook title: Title style `\an8 \pos(540,300)`. **USE PYTHON RAW STRINGS** (\a \f \t get eaten).
Burn LAST in the chain: `subtitles=captions.ass` (run from the file's dir, no fontsdir). See
`scripts/example-captions.ass`.

### 5. Auto b-roll — screenshots of tools/sites mentioned (Playwright)
Scan transcript for named TOOLS/BRANDS/SITES; map each to a homepage URL. `browser_navigate` +
`browser_take_screenshot`. Playwright MCP may only be allowed to write into its own output folder
(e.g. a `.playwright-mcp` temp dir) — pass that ABSOLUTE path, then copy the file out to your media folder. **Space inserts ~12–15s apart.**

### 6. Floating LIQUID-GLASS panels for the b-roll
PIL render ~54 frames (1.8s@30) of the screenshot in a frosted white-glass rounded card (white frame
alpha~215 + cyan GaussianBlur outer glow + top highlight) that floats up (ease-out) + fades in, holds,
floats up + fades out → encode `qtrle .mov` (alpha) → `ffmpeg -itsoffset T -i ins.mov` +
`overlay=0:0:enable='between(t,T,T+1.8)':eof_action=pass`. (For TRUE backdrop-blur glass build the
panel in HyperFrames instead.)

### 7. Green-screen CHARACTER walk-ins on their name
Find the character's name in the transcript. Prefer a **real green-screen clip** (one-pass key) over
rembg. Sample the exact key colour from your clip (e.g. `#0CA11B`). CLEAN key =
`chromakey=0x0CA11B:0.14:0.05` (gentle similarity, NO despill — aggressive settings erase the character). Run it
across the bottom: `[gs]chromakey=...,scale=-1:800[chr]; [v][chr]overlay=x='369-1180*(t-T)/1.6':y=1090:
enable='between(t,T,T+1.6)'`. No green source? → `rembg` (u2net) per frame + crop to character window.
Build a "sticker pack" of moves (walk/point/wave/shrug) to auto-pick per mention.

### 8. SFX + final render
Synth whoosh: `anoisesrc=d=0.45:c=pink` + highpass/lowpass/afade. One per insert/cut. Mix:
`asplit` → `adelay` each → `[0:a][...]amix=inputs=N:normalize=0:duration=first` (normalize=0 keeps voice
full). amix is acceptable for SFX beds only. NEVER amix multi-chunk voiceover (distortion) — place VO
chunks by raw sample offset instead. Final pass = chain all video overlays, subtitles LAST, map [v]+[a],
libx264 crf 19, `-movflags +faststart -profile:v high -level:v 4.1 -pix_fmt yuv420p` (some Windows players will not open it otherwise). For hardware encode use your GPU's encoder (h264_amf / h264_nvenc / h264_videotoolbox). Circular
face-cam PiP: shrink the face cam BEFORE alpha-masking (about 3x faster).

## Layer order (matters)
video → glass b-roll panels → character walk-in → **captions (burned last so nothing hides them)**.

## Output
9:16 MP4, ~30s, usually <40MB (small enough for most chat apps), saved to your media folder. Verify a few frames
yourself first, then have an independent reviewer (e.g. a fresh subagent) score it; aim for 7+ out of 10 on
hook, pacing, captions, visuals and audio before it goes to the user as done.

## Density upgrade (to hit reference-level retention)
Beyond tool screenshots, add a visual every 1–2s: **AI-generated cinematic shots for CONCEPTS** the speaker talks
about (gpt_image_2 / nano_banana → glass panel or full-screen cutaway), quick kinetic text hits, and
character cameos. That density is what removes the retention drop.
Some image models (e.g. Flow's image models) cost 0 credits; submit in the Flow web UI by hand or through your own
browser automation. Before any paid generation, send the user the prompt and the cost and wait for an explicit go.

## Operating model
The user records raw (talk to camera, or green-screen a character) → drops it → this skill does 100% of the
creative edit → the user reacts with TASTE (yes / no / "move that" / "too close"). Default to strong choices;
the user only overrides. Their taste is the asset; the skill is the execution.
