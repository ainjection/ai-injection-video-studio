"""
yt-remix · concat per-scene MP4s into final.mp4
Usage: python concat_final.py <project_dir>
Reads clips/scene_NN.mp4 in order, produces final.mp4 in project root.
"""
import io, os, subprocess, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        print("usage: python concat_final.py <project_dir>", file=sys.stderr)
        sys.exit(2)
    DIR = Path(sys.argv[1])
    clip_dir = DIR / "clips"
    clips = sorted(clip_dir.glob("scene_*.mp4"))
    if not clips:
        print(f"no clips found in {clip_dir}", file=sys.stderr)
        sys.exit(1)
    list_file = DIR / "_concat.txt"
    list_file.write_text(
        "\n".join(f"file '{p.as_posix()}'" for p in clips),
        encoding="utf-8",
    )
    final = DIR / "final.mp4"
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        str(final),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("STDERR:\n", r.stderr[-3000:])
        raise SystemExit("concat failed")
    sz = final.stat().st_size
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final)],
        text=True
    ).strip()
    print(f"final -> {final}  ({sz/1024/1024:.1f} MB, {dur}s)")

if __name__ == "__main__":
    main()
