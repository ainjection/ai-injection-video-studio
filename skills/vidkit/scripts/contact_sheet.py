#!/usr/bin/env python3
"""vidkit stage 2 - per segment: a 4x3 motion contact sheet + 5 full-res ground-truth frames.
Usage: python contact_sheet.py <slug>
Output: contact-sheets/seg_NN.jpg  (read L->R, top->bottom = time 0->end)
        frames/seg_NN/gt_{0,25,50,75,100}.png  (full res, for text + grading)
"""
import sys, os, json, subprocess
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def main():
    if len(sys.argv) < 2:
        print("usage: python contact_sheet.py <slug>"); sys.exit(1)
    slug = sys.argv[1]
    proj = ROOT / slug
    segs = json.loads((proj / "segments.json").read_text())
    csdir = proj / "contact-sheets"; csdir.mkdir(exist_ok=True)
    frdir = proj / "frames"; frdir.mkdir(exist_ok=True)

    for seg in segs:
        n = seg["n"]; segfile = proj / "segments" / seg["file"]; d = seg["duration"]

        # 4x3 contact sheet: 12 evenly sampled frames tiled. Use fps-based sampling.
        sheet = csdir / f"seg_{n:02d}.jpg"
        # sample 12 frames across the clip: select every (NF/12)th frame
        vf = ("select='not(mod(n,max(1,floor(t*0+"
              "1))))'")  # placeholder replaced below
        # simpler + robust: use thumbnail-by-time via fps filter to get ~12 frames
        rate = max(0.1, 12.0 / max(d, 0.5))
        r = run(["ffmpeg", "-y", "-i", str(segfile),
                 "-vf", f"fps={rate},scale=480:-2,tile=4x3:padding=6:color=black",
                 "-frames:v", "1", "-update", "1", str(sheet)])
        if r.returncode != 0:
            print(f"[cs] seg {n} sheet failed:\n", r.stderr[-500:])

        # 5 full-res ground-truth frames at 0/25/50/75/100%
        gtdir = frdir / f"seg_{n:02d}"; gtdir.mkdir(exist_ok=True)
        for pct in (0, 25, 50, 75, 100):
            t = max(0.0, min(d - 0.05, d * pct / 100.0))
            gt = gtdir / f"gt_{pct:03d}.png"
            run(["ffmpeg", "-y", "-ss", f"{t:.3f}", "-i", str(segfile),
                 "-frames:v", "1", str(gt)])
        print(f"[cs] seg {n:02d}: sheet + 5 gt frames")

    print(f"[cs] contact sheets -> {csdir}")
    print(f"[cs] ground-truth frames -> {frdir}")
    print("[cs] NEXT: Read each contact sheet + gt frames, write gemini-notes/seg_NN.md "
          "(prompt in templates/prompts/gemini-segment-prompt.md). Transcribe text char-for-char.")

if __name__ == "__main__":
    main()
