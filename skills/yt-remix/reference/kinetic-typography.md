# Style recipe · kinetic-typography — LOCKED, proven 2026-05-19

**Proof source:** CloakBrowser — "The First Browser Built for AI Agents" (https://www.youtube.com/watch?v=kVcOA5txllM)
**Output:** 26 scenes / 5m 03s / 0 paid generation spend

For sources that rely purely on animated text + motion graphics on bold backgrounds. No people, no characters, no live footage.

## Style tells

- Big bold typography fills most of the frame
- Dark background (#0a0a0f or similar near-black), brand accent colour
- Text appears word-by-word or line-by-line with GSAP motion (slide, scale, rotate, slam)
- Voice-over carries meaning; text + diagrams reinforce each beat
- Technical explainers, AI/dev tools, brand content, "here's the truth" formats

## Brand palette (AI Injection defaults)

| Role | Value |
|---|---|
| Background | `#0a0a0f` |
| Accent cyan | `#00d4ff` |
| Accent magenta | `#ff006e` |
| Danger red | `#ff4444` |
| Warning amber | `#ffaa00` |
| Success green | `#00ff88` |
| Grid lines | `rgba(0,212,255,0.03)` |
| Font | `'Segoe UI', system-ui, -apple-system, sans-serif` |
| Mono font | `'Courier New', monospace` |

If the source has a strong brand colour, **detect it from keyframes** and override accent cyan.

---

## Phase 4 — Pose plan for kinetic-typography

Instead of "poses" (no character), each scene gets a **visual_spec** that describes the HyperFrames HTML composition:

```json
{
  "id": "03",
  "title": "Chromium origin story",
  "src_time": "0:09–0:16",
  "duration_s": 6.8,
  "original_vo": "...",
  "new_vo": "...",
  "tool": "hyperframes",
  "visual_spec": "Side-by-side panels: left=CHROMIUM 2008 with green tick marks, right=YOUR AGENT 2026 with red leak tags. Both fade in, then leak tags pulse. Background grid, dark bg."
}
```

Scene count: **aim for one scene per VO beat** — roughly match the source's cut rate. CloakBrowser had 26 scenes across 5 minutes = ~1 scene per 12s average, but individual scenes ranged from 1.6s (single word punch) to 27s (comparison table that builds row by row).

### Gate 1 dry-run

`plan/dry-run.html` must show:
- Scene list: id · title · VO text · visual_spec · duration_s
- Pipeline summary: edge-tts VO gen → HyperFrames HTML render → ffmpeg mux → concat
- Cost card: "£0 Higgsfield / £0 ElevenLabs — all free tooling"

---

## Phase 5 (proof scene for kinetic-typography)

- **No mascot gen needed** (zero Higgsfield)
- Pick the most technically complex scene for proof (e.g. a split terminal comparison or a sequence diagram)
- Write its `scenes/scene_NN/index.html` manually (don't use gen script yet)
- Lint, render, mux VO → show the user
- **This is Gate 2**

---

## Exact pipeline — proven

### Step 1 — Generate all VOs

```python
# gen_vo.py — proven pattern
import subprocess, sys, os

voice = "en-GB-RyanNeural"
out_dir = os.path.join(os.environ.get("YT_REMIX_ROOT", "yt-remix"), "<slug>", "voiceover")
os.makedirs(out_dir, exist_ok=True)

scenes = [
    ("01", "VO text for scene 01..."),
    # ...
]

for sid, text in scenes:
    out = os.path.join(out_dir, f"scene_{sid}.mp3")
    if os.path.exists(out):
        print(f"  scene {sid}: already exists, skip")
        continue
    result = subprocess.run(
        [sys.executable, "-m", "edge_tts", "--voice", voice, "--text", text, "--write-media", out],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"  scene {sid} FAILED: {result.stderr}", file=sys.stderr)
```

**Critical:** use `[sys.executable, "-m", "edge_tts", ...]` — NOT `["edge-tts", ...]` (not a CLI script).

Measure actual VO durations after generation:
```bash
for f in voiceover/*.mp3; do
  dur=$(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$f")
  echo "$f: ${dur}s"
done
```
Use the **actual durations** to set `data-duration` in each HTML scene, not estimated durations.

### Step 2 — Generate all HTML scenes

Write `gen_scenes.py` with two helper functions:

```python
GSAP_CDN = "https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"

def base_head(sid, extra_css=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ width: 1920px; height: 1080px; overflow: hidden;
    background: #0a0a0f;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif; }}
{extra_css}
</style>
</head>
<body>
<div data-composition-id="scene{sid}" data-start="0" data-width="1920" data-height="1080"
     style="position:relative;width:1920px;height:1080px;overflow:hidden;">
<!-- BG grid -->
<div style="position:absolute;inset:0;background:#0a0a0f;"></div>
<div style="position:absolute;inset:0;background-image:linear-gradient(rgba(0,212,255,0.03) 1px,transparent 1px),linear-gradient(90deg,rgba(0,212,255,0.03) 1px,transparent 1px);background-size:80px 80px;"></div>
"""

def base_foot(sid, js):
    return f"""<script src="{GSAP_CDN}"></script>
<script>
window.__timelines=window.__timelines||{{}};
const tl=gsap.timeline({{paused:true}});
{js}
window.__timelines["scene{sid}"]=tl;
</script>
</div></body></html>"""
```

**HyperFrames HTML lint rules (every scene must pass `npx hyperframes@latest lint`):**
- Root `<div>` needs `data-composition-id="scene{sid}"`, `data-start="0"`, `data-width="1920"`, `data-height="1080"`
- Every timed element: `class="clip"` + `data-start` + `data-duration` + `data-track-index` (unique integer)
- Timeline: `window.__timelines["scene{sid}"] = tl`
- No `repeat: -1` — use `repeat: N` where `N = Math.floor(remaining_duration / cycle) - 1`
- Overlapping GSAP tweens on the same property + element → add `overwrite: "auto"` to the later tween
- GSAP timeline registered after all tweens, not before

Run lint for all scenes before rendering:
```bash
for i in 01 02 03 ...; do
  echo "=== scene_$i ===" && npx hyperframes@latest lint scenes/scene_$i 2>&1 | tail -3
done
```
Fix all errors. Warnings are acceptable if `overwrite:"auto"` is already present.

### Step 3 — Batch render (CPU, no --gpu)

```bash
for i in 01 02 03 ...; do
  npx hyperframes@latest render scenes/scene_$i -o renders/scene_$i-visuals.mp4 --fps 30
done
```

HyperFrames **auto-detects duration** from the GSAP timeline — do NOT pass `--duration`.

### Step 4 — Mux VO audio per scene

```bash
for i in 01 02 03 ...; do
  ffmpeg -i renders/scene_$i-visuals.mp4 -i voiceover/scene_$i.mp3 \
    -c:v copy -c:a aac -shortest -y renders/scene_$i-final.mp4
done
```

### Step 5 — Concat all scenes

Write `renders/concat_list.txt` with **absolute paths** (relative paths fail):
```
file '<work-dir>/yt-remix/<slug>/renders/scene_01-final.mp4'
file '<work-dir>/yt-remix/<slug>/renders/scene_02-final.mp4'
...
```

```bash
ffmpeg -f concat -safe 0 -i renders/concat_list.txt -c copy -y renders/<slug>-draft.mp4
```

### Step 6 — Maximum-compatibility encode (chat apps, older players)

```bash
ffmpeg -i renders/<slug>-draft.mp4 \
  -c:v libx264 -profile:v baseline -level 3.1 -pix_fmt yuv420p \
  -movflags +faststart -c:a aac -b:a 128k \
  -y renders/<slug>-tg.mp4
```

### Step 7 — Self-review

Calculate cumulative timestamps (start + 40% through each scene), extract frames, view all via Read tool, fix any blank or broken scenes before shipping.

```bash
ffmpeg -ss <t> -i renders/<slug>-draft.mp4 -frames:v 1 -vf "scale=640:-1" \
  -y renders/review_frames/s<id>.jpg
```

---

## Visual scene types + GSAP patterns

| Scene type | When to use | Key GSAP pattern |
|---|---|---|
| **Full-frame punch** | Single key word/claim (e.g. "BAKED.") | `fromTo` scale 2→1, `back.out(1.5)`, fade at 80% |
| **Split terminal** | Code comparison (left=bad, right=good) | Two `fromTo` y:30→0, staggered, result lines fade in 1s apart |
| **Comparison table** | Feature matrix (tick/cross grid) | Header row first, then rows stagger in with `0.15s` gap |
| **Flow diagram** | Architecture / pipeline flow | Nodes scale in → arrows draw (width 0→N) → labels fade |
| **Sequence diagram** | 3-swimlane protocol trace | Arrows `fromTo` width 0→full per step, timestamps alongside |
| **Stat pills** | Build times, star counts, prices | `fromTo` y:30→0 stagger, optional pulse glow |
| **Code diff** | Before/after import swap | Red strikethrough line grows, green line types in |
| **Counter sweep** | N tells → 0 | Items cross through, counter label morphs colour |
| **Pyramid** | Depth-of-solution stack | Bars scale from left, label fades, depth label slides right |
| **GitHub mockup** | Changelog, readme, stars | Ken Burns slow pan `to(y:-80, 7s)` |
| **Dark-bg + text** | No Higgsfield available | Radial gradient simulating screen glow, stat pills slam in |

---

## Common layout dimensions (1920×1080)

- Left/right margin: `80px`
- Centre divider: `x: 960px`
- Panel width (split layout): `760px`
- Panel top: `210px` (after pill + header row)
- Terminal body padding: `28px 32px`
- Mono font size: `22px`, line-height `1.8`
- Body large text: `48–72px` weight 700–900
- Counter/impact text: `120–200px` weight 900
- Pill badge: `padding: 10px 28px`, `border-radius: 999px`

---

## Hard rules

1. `repeat: -1` → lint error. Always use finite repeat.
2. Overlapping tweens on same element/property → `overwrite: "auto"`.
3. `window.__timelines["sceneNN"] = tl` must match `data-composition-id="sceneNN"` exactly.
4. Keep media on a data drive with room, not the system drive.
5. No `--gpu` on hyperframes render.
6. Render video silent first, mux original audio once at end (AAC glitch at every concat seam otherwise).
7. ffmpeg concat list needs absolute paths with single quotes: `file '/abs/path/...'`.
8. HyperFrames auto-detects duration — don't pass `--duration` flag.
