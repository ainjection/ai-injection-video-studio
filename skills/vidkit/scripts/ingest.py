#!/usr/bin/env python3
"""vidkit stage 0 - ingest a reference video (URL or local path) into the project dir.
Usage: python ingest.py <url|path> <slug>
Output: $VIDKIT_ROOT/<slug>/source.mp4 + source.json (ffprobe metadata)
"""
import sys, os, json, subprocess, shutil
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def main():
    if len(sys.argv) < 3:
        print("usage: python ingest.py <url|path> <slug>"); sys.exit(1)
    src, slug = sys.argv[1], sys.argv[2]
    proj = ROOT / slug
    proj.mkdir(parents=True, exist_ok=True)
    out = proj / "source.mp4"

    if src.startswith("http"):
        print(f"[ingest] downloading {src}")
        r = run(["yt-dlp", "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4",
                 "-o", str(out), src])
        if r.returncode != 0:
            print("[ingest] yt-dlp failed:\n", r.stderr[-1500:]); sys.exit(1)
    else:
        p = Path(src)
        if not p.exists():
            print(f"[ingest] file not found: {src}"); sys.exit(1)
        shutil.copyfile(p, out)
        print(f"[ingest] copied local file -> {out}")

    # probe
    r = run(["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams",
             "-show_format", str(out)])
    if r.returncode != 0:
        print("[ingest] ffprobe failed"); sys.exit(1)
    probe = json.loads(r.stdout)
    v = next((s for s in probe["streams"] if s.get("codec_type") == "video"), {})
    # parse fps like "30000/1001"
    fr = v.get("r_frame_rate", "30/1")
    try:
        num, den = fr.split("/"); fps = round(float(num) / float(den), 3)
    except Exception:
        fps = 30.0
    meta = {
        "slug": slug, "source": src,
        "width": int(v.get("width", 0)), "height": int(v.get("height", 0)),
        "fps": fps, "duration": float(probe["format"].get("duration", 0)),
    }
    (proj / "source.json").write_text(json.dumps(meta, indent=2))
    print(f"[ingest] {meta['width']}x{meta['height']} @ {meta['fps']}fps  "
          f"{meta['duration']:.1f}s  ->  {out}")
    print(f"[ingest] wrote {proj/'source.json'}")

if __name__ == "__main__":
    main()
