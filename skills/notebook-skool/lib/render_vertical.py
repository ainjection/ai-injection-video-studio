"""
Render a single vertical (1080x1920) scene from one slide + one voiceover MP3.
Templated from the proven reference build.

Usage:
  python render_vertical.py <slide_png> <vo_mp3> <caption_text> <output_mp4> <project_dir>

  project_dir must contain a `fonts/` subdir with Caveat.ttf
"""
import io, os, subprocess, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

W, H = 1080, 1920
FPS = 30

def tstr(s):
    h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
    return f"{h:01d}:{m:02d}:{sec:05.2f}"

def make_ass(scene_id, dur, caption_text, project_dir):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Caveat,90,&H00ffd400,&H00FFFFFF,&H00111111,&H66000000,-1,0,0,0,100,100,0,0,1,6,0,2,40,40,240,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    t_in = 0.2
    t_out = max(t_in + 0.3, dur - 0.1)
    rot = -2 if (scene_id % 2) else 2
    fx = (
        "{\\fad(80,140)\\fscx60\\fscy60"
        "\\t(0,140,\\fscx110\\fscy110)"
        "\\t(140,260,\\fscx100\\fscy100)"
        f"\\frz{rot}}}"
    )
    body = f"Dialogue: 0,{tstr(t_in)},{tstr(t_out)},Cap,,0,0,0,,{fx}{caption_text}\n"
    ass = Path(project_dir) / f"_scene_{scene_id:02d}.ass"
    ass.write_text(head + body, encoding="utf-8")
    return ass.name

def render_scene(scene_id, slide_png, vo_mp3, caption_text, out_path, project_dir):
    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(vo_mp3)],
        text=True
    ).strip())
    ass_rel = make_ass(scene_id, dur, caption_text, project_dir)

    vf = (
        f"[0:v]drawbox=x=0:y=0:w={W}:h=200:color=#0a0e1a:t=fill,"
        f"drawtext=fontfile=fonts/Caveat.ttf:text='AI INJECTION':x=(w-tw)/2:y=80:fontsize=80:fontcolor=#00d4ff,"
        f"drawbox=x=0:y={H-300}:w={W}:h=300:color=#0a0e1a:t=fill[bg];"
        f"[1:v]scale={W}:-1:flags=lanczos[slide];"
        f"[bg][slide]overlay=x='(W-w)/2':y='(H-h)/2 - 60 + 8*sin(2*PI*0.5*t)'[v0];"
        f"[v0]subtitles=filename={ass_rel}:fontsdir=fonts[vout]"
    )
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"color=c=#0a0e1a:s={W}x{H}:r={FPS}:d={dur:.2f}",
        "-loop", "1", "-t", f"{dur:.2f}", "-i", str(slide_png),
        "-i", str(vo_mp3),
        "-filter_complex", vf,
        "-map", "[vout]", "-map", "2:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-crf", "22", "-preset", "veryfast", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-t", f"{dur:.2f}",
        str(out_path),
    ]
    r = subprocess.run(cmd, cwd=str(project_dir), capture_output=True, text=True)
    if r.returncode != 0:
        print(f"STDERR:", r.stderr[-2500:])
        raise SystemExit(f"scene {scene_id} render failed")
    return out_path

def main():
    if len(sys.argv) != 6:
        print("usage: python render_vertical.py <slide> <vo> <caption> <out_mp4> <project_dir>", file=sys.stderr)
        sys.exit(2)
    scene_id = int(Path(sys.argv[1]).stem.split("_")[1])
    render_scene(scene_id, sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    print(f"ok -> {sys.argv[4]}")

if __name__ == "__main__":
    main()
