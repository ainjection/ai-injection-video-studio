#!/usr/bin/env python3
"""vidkit stage 1 - segment the source via scene detection with a 5s hard cap.
Usage: python segment.py <slug> [scene_threshold] [max_len]
Output: $VIDKIT_ROOT/<slug>/segments/segment_NN.mp4 + segments.json
Logic: ffmpeg scene-detect -> cut points; merge points <1s apart; hard-split any
span >max_len at max_len boundaries; frame-accurate re-encode each segment.
"""
import sys, os, json, subprocess, re
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def main():
    if len(sys.argv) < 2:
        print("usage: python segment.py <slug> [threshold=0.3] [max_len=5.0]"); sys.exit(1)
    slug = sys.argv[1]
    thr = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
    maxlen = float(sys.argv[3]) if len(sys.argv) > 3 else 5.0
    proj = ROOT / slug
    src = proj / "source.mp4"
    meta = json.loads((proj / "source.json").read_text())
    dur = meta["duration"]

    # 1. scene-cut timestamps
    print(f"[segment] detecting scenes (threshold {thr})...")
    r = run(["ffmpeg", "-i", str(src), "-vf", f"select='gt(scene,{thr})',showinfo",
             "-an", "-f", "null", "-"])
    cuts = sorted(float(m) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr))

    # 2. build boundary list [0, ...cuts..., dur]; merge boundaries <1s apart
    bounds = [0.0] + cuts + [dur]
    merged = [bounds[0]]
    for b in bounds[1:]:
        if b - merged[-1] >= 1.0:
            merged.append(b)
    if merged[-1] < dur - 0.05:
        merged.append(dur)

    # 3. hard-split any span > maxlen
    final = [merged[0]]
    for i in range(1, len(merged)):
        start, end = final[-1], merged[i]
        span = end - start
        if span > maxlen:
            n = int(span // maxlen) + (1 if span % maxlen > 0.1 else 0)
            step = span / n
            for k in range(1, n):
                final.append(round(start + k * step, 3))
        final.append(round(end, 3))

    # 4. cut segments (frame-accurate re-encode)
    segdir = proj / "segments"
    segdir.mkdir(exist_ok=True)
    for f in segdir.glob("segment_*.mp4"):
        f.unlink()
    index = []
    for i in range(len(final) - 1):
        s, e = final[i], final[i + 1]
        if e - s < 0.3:  # skip slivers
            continue
        n = len(index) + 1
        outp = segdir / f"segment_{n:02d}.mp4"
        rr = run(["ffmpeg", "-y", "-ss", str(s), "-to", str(e), "-i", str(src),
                  "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-an", str(outp)])
        if rr.returncode != 0:
            print(f"[segment] cut {n} failed:\n", rr.stderr[-600:]); continue
        index.append({"n": n, "start": round(s, 3), "end": round(e, 3),
                      "duration": round(e - s, 3), "file": outp.name})

    (proj / "segments.json").write_text(json.dumps(index, indent=2))
    print(f"[segment] {len(index)} segments -> {segdir}")
    for seg in index:
        print(f"  seg {seg['n']:02d}  {seg['start']:6.2f}-{seg['end']:6.2f}s  ({seg['duration']:.2f}s)")
    print(f"[segment] wrote {proj/'segments.json'} -- SHOW THIS TO THE USER before stage 2")

if __name__ == "__main__":
    main()
