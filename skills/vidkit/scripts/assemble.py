#!/usr/bin/env python3
"""vidkit stage 9 - assemble rendered segments into the final mp4 (single encode).
Usage: python assemble.py <slug> [--vo vo.wav] [--music music.mp3] [--vcodec libx264]
Output: $VIDKIT_ROOT/<slug>/out/final.mp4
Concat demuxer is safe here (all segments share specs from one Remotion project). Audio is muxed
ONCE at the end (never per-segment - AAC seam ticks). Default encoder libx264; pass --vcodec
h264_amf / h264_nvenc / h264_videotoolbox to use your GPU encoder.
"""
import sys, os, json, subprocess, argparse
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--vo")
    ap.add_argument("--music")
    ap.add_argument("--bitrate", default="12M")
    ap.add_argument("--vcodec", default="libx264")
    args = ap.parse_args()
    proj = ROOT / args.slug
    renders = proj / "renders"
    segs = json.loads((proj / "segments.json").read_text())
    outdir = proj / "out"; outdir.mkdir(exist_ok=True)

    # concat list in segment order
    files = []
    for seg in segs:
        f = renders / f"seg_{seg['n']:02d}.mp4"
        if f.exists():
            files.append(f)
        else:
            print(f"[assemble] WARNING missing render: {f.name} (skipped)")
    if not files:
        print("[assemble] no rendered segments found"); sys.exit(1)
    listf = outdir / "concat.txt"
    listf.write_text("".join(f"file '{f.as_posix()}'\n" for f in files))

    silent = outdir / "final_silent.mp4"
    r = run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listf),
             "-c:v", args.vcodec, "-b:v", args.bitrate,
             "-movflags", "+faststart", "-profile:v", "high", "-level:v", "4.1",
             "-pix_fmt", "yuv420p", str(silent)])
    if r.returncode != 0:
        print("[assemble] concat/encode FAILED:\n", r.stderr[-1500:]); sys.exit(1)
    print(f"[assemble] video assembled -> {silent.name}")

    final = outdir / "final.mp4"
    if args.vo or args.music:
        # build audio: VO at 1.0 + music at 0.5 (house floor) mixed once
        inputs = ["-i", str(silent)]
        filters = []
        amap = []
        idx = 1
        if args.vo:
            inputs += ["-i", args.vo]; filters.append(f"[{idx}:a]volume=1.0[vo]"); amap.append("[vo]"); idx += 1
        if args.music:
            inputs += ["-i", args.music]; filters.append(f"[{idx}:a]volume=0.5[mu]"); amap.append("[mu]"); idx += 1
        if len(amap) == 1:
            fc = ";".join(filters) + f";{amap[0]}anull[aout]"
        else:
            fc = ";".join(filters) + f";{''.join(amap)}amix=inputs={len(amap)}:duration=first:normalize=0[aout]"
        r = run(["ffmpeg", "-y"] + inputs + ["-filter_complex", fc,
                 "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
                 "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)])
        if r.returncode != 0:
            print("[assemble] audio mux FAILED:\n", r.stderr[-1200:]); sys.exit(1)
        silent.unlink(missing_ok=True)
    else:
        silent.rename(final)
    print(f"[assemble] DONE -> {final}")
    print("[assemble] VERIFY before claiming done: ffprobe dims/dur + extract & Read frames.")

if __name__ == "__main__":
    main()
