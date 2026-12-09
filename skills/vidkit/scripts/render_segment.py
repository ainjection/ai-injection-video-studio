#!/usr/bin/env python3
"""vidkit stage 8 - render one segment composition to mp4 (CPU only - swangle).
Usage: python render_segment.py <slug> <NN>
Output: $VIDKIT_ROOT/<slug>/renders/seg_NN.mp4
CPU (swangle) is the safe default; GPU GL paths fail on some machines. The final
encode happens once at assembly (assemble.py).
"""
import sys, os, json, subprocess
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def main():
    if len(sys.argv) < 3:
        print("usage: python render_segment.py <slug> <NN>"); sys.exit(1)
    slug = sys.argv[1]; nn = int(sys.argv[2])
    proj = ROOT / slug
    rem = proj / "remotion"
    outdir = proj / "renders"; outdir.mkdir(exist_ok=True)
    out = outdir / f"seg_{nn:02d}.mp4"
    comp = f"Seg-{nn:02d}"
    npx = "npx.cmd" if os.name == "nt" else "npx"
    cmd = [npx, "remotion", "render", comp, str(out),
           "--gl=swangle", "--concurrency=4"]
    print(f"[render] {comp} -> {out} (CPU/swangle)")
    r = subprocess.run(cmd, cwd=str(rem))
    if r.returncode != 0:
        print(f"[render] FAILED for {comp}"); sys.exit(1)
    print(f"[render] done -> {out}")

if __name__ == "__main__":
    main()
