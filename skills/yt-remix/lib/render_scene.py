"""
yt-remix · single-scene render template (cartoon-explainer style)
Templated from a signed-off proof scene render.

Usage:
  python render_scene.py <project_dir> <scene_id> <scene_json>

scene_json file format:
  {
    "scene_id": 2,
    "duration": 24.86,
    "width": 1920,
    "height": 1080,
    "fps": 30,
    "font_name": "Caveat",
    "vo_path": "voiceover/scene_02.mp3",
    "poses": [
      {"png": "scenes/scene_02_yawn.png",        "t_in": 0.00, "t_out": 3.10},
      {"png": "scenes/scene_02_pose1.png",       "t_in": 3.10, "t_out": 6.20},
      ...
    ],
    "captions": [
      {"text": "1.",            "t_in": 0.20, "t_out": 3.00},
      {"text": "WAKE UP",       "t_in": 3.20, "t_out": 6.10},
      ...
    ]
  }
"""
import io, json, os, subprocess, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def tstr(s):
    h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
    return f"{h:01d}:{m:02d}:{sec:05.2f}"

def make_ass(out_path, W, H, font_name, dur, captions):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Bot,{font_name},200,&H00111111,&H00FFFFFF,&H00FFFFFF,&H66000000,-1,0,0,0,100,100,0,0,1,10,0,2,40,40,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    rows = []
    for cap in captions:
        text = cap["text"]
        t_in = cap["t_in"]
        t_out = min(cap["t_out"], dur - 0.05)
        if t_in >= t_out:
            continue
        rot = -3 if (len(text) % 2) else 3
        fx = (
            "{\\fad(80,140)"
            "\\fscx60\\fscy60"
            "\\t(0,140,\\fscx110\\fscy110)"
            "\\t(140,220,\\fscx100\\fscy100)"
            f"\\frz{rot}}}"
        )
        rows.append(f"Dialogue: 0,{tstr(t_in)},{tstr(t_out)},Bot,,0,0,0,,{fx}{text}")
    Path(out_path).write_text(head + "\n".join(rows) + "\n", encoding="utf-8")

def render_scene(project_dir, scene):
    DIR = Path(project_dir)
    W = scene.get("width", 1920)
    H = scene.get("height", 1080)
    FPS = scene.get("fps", 30)
    DUR = scene["duration"]
    FONT = scene.get("font_name", "Caveat")
    POSES = scene["poses"]
    sid = scene["scene_id"]

    ass_name = f"_render_scene_{sid:02d}.ass"
    make_ass(DIR / ass_name, W, H, FONT, DUR, scene["captions"])

    inputs = [
        "-f", "lavfi", "-i", f"color=c=white:s={W}x{H}:r={FPS}:d={DUR:.2f}",
    ]
    for p in POSES:
        inputs += ["-loop", "1", "-t", f"{DUR:.2f}", "-i", str(DIR / p["png"])]
    inputs += ["-i", str(DIR / scene["vo_path"])]

    parts = []
    for idx, _ in enumerate(POSES, start=1):
        parts.append(f"[{idx}:v]scale=1600:-1:flags=lanczos[p{idx}]")

    prev = "[0:v]"
    overlays = []
    for idx, p in enumerate(POSES, start=1):
        bx = f"(W-w)/2 + 4*sin(2*PI*0.4*t)"
        by = f"(H-h)/2 - 60 + 6*sin(2*PI*0.5*t)"
        cur = f"[v{idx}]"
        overlays.append(
            f"{prev}[p{idx}]overlay=x='{bx}':y='{by}':enable='between(t,{p['t_in']},{p['t_out']})'{cur}"
        )
        prev = cur

    overlays.append(f"{prev}subtitles=filename={ass_name}:fontsdir=fonts[vout]")

    filtergraph = ";".join(parts + overlays)

    out_path = DIR / "clips" / f"scene_{sid:02d}.mp4"
    out_path.parent.mkdir(exist_ok=True, parents=True)
    cmd = [
        "ffmpeg", "-y", *inputs,
        "-filter_complex", filtergraph,
        "-map", "[vout]", "-map", f"{len(POSES)+1}:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-crf", "22", "-preset", "veryfast", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        "-t", f"{DUR:.2f}",
        str(out_path),
    ]
    print(f"render scene {sid:02d} ({DUR:.2f}s, {len(POSES)} poses, {len(scene['captions'])} captions)")
    r = subprocess.run(cmd, cwd=DIR, capture_output=True, text=True)
    if r.returncode != 0:
        print("STDERR:\n", r.stderr[-3000:])
        raise SystemExit(f"scene {sid} render failed")
    sz = out_path.stat().st_size
    print(f"  ok -> {out_path}  ({sz/1024/1024:.1f} MB)")
    return out_path

def main():
    if len(sys.argv) != 4:
        print("usage: python render_scene.py <project_dir> <scene_id> <scene_json>", file=sys.stderr)
        sys.exit(2)
    project_dir = sys.argv[1]
    scene_id = int(sys.argv[2])
    scene_json = sys.argv[3]
    scene = json.loads(Path(scene_json).read_text(encoding="utf-8"))
    if scene.get("scene_id") != scene_id:
        scene["scene_id"] = scene_id
    render_scene(project_dir, scene)

if __name__ == "__main__":
    main()
