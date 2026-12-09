#!/usr/bin/env python3
"""vidkit stage 7 - render stills from a segment comp at the 5 ground-truth timestamps and
build side-by-side comparisons for grading (cheap, before a full render).
Usage: python grade_frames.py <slug> <NN>
Output: grade/seg_NN/compare_{0,25,50,75,100}.jpg  (original | rendered)
Then: Read the comparisons, score with templates/prompts/grade-rubric.md, refine, repeat until >=9.
"""
import sys, os, json, subprocess
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

def main():
    if len(sys.argv) < 3:
        print("usage: python grade_frames.py <slug> <NN>"); sys.exit(1)
    slug = sys.argv[1]; nn = int(sys.argv[2])
    proj = ROOT / slug
    rem = proj / "remotion"
    meta = json.loads((proj / "source.json").read_text())
    segs = {s["n"]: s for s in json.loads((proj / "segments.json").read_text())}
    seg = segs[nn]
    fps = meta["fps"]
    frames = max(1, round(seg["duration"] * fps))
    comp = f"Seg-{nn:02d}"
    gtdir = proj / "frames" / f"seg_{nn:02d}"
    gdir = proj / "grade" / f"seg_{nn:02d}"; gdir.mkdir(parents=True, exist_ok=True)
    npx = "npx.cmd" if os.name == "nt" else "npx"

    for pct in (0, 25, 50, 75, 100):
        frame_idx = min(frames - 1, round((frames - 1) * pct / 100.0))
        rendered = gdir / f"r_{pct:03d}.png"
        r = run([npx, "remotion", "still", comp, str(rendered),
                 f"--frame={frame_idx}", "--gl=swangle"], cwd=str(rem))
        if r.returncode != 0:
            print(f"[grade] still {comp}@{frame_idx} FAILED:\n", r.stderr[-500:]); continue
        gt = gtdir / f"gt_{pct:03d}.png"
        cmp = gdir / f"compare_{pct:03d}.jpg"
        if gt.exists():
            run(["ffmpeg", "-y", "-i", str(gt), "-i", str(rendered),
                 "-filter_complex", "[0]scale=640:-2[a];[1]scale=640:-2[b];[a][b]hstack",
                 str(cmp)])
        print(f"[grade] {pct:3d}%  frame {frame_idx}  -> {cmp.name}")
    print(f"[grade] comparisons -> {gdir}")
    print("[grade] NEXT: Read compare_*.jpg (left=original, right=yours). Score with grade-rubric.md. "
          "Fix Seg_NN.tsx, rerun. >=9/10 -> show user, then render_segment.py.")

if __name__ == "__main__":
    main()
