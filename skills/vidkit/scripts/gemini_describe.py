#!/usr/bin/env python3
"""vidkit stage 3 (PRIMARY vision engine) - Gemini reads the actual segment VIDEO and returns
frame-accurate motion notes. Gemini is the only model that natively understands video.

Usage:
  python gemini_describe.py <slug> [--model gemini-pro-latest]        # all segments in a project
  python gemini_describe.py --file <path.mp4> [--model ...]           # one-off test on any clip

Needs GEMINI_API_KEY in env and the google-genai lib. Model default = gemini-pro-latest
(always the newest Pro; override with --model, e.g. gemini-3.1-pro-preview / gemini-3.5-flash).
Output: gemini-notes/seg_NN.md  (or prints to stdout for --file).
Falls back gracefully: on any error it tells you to use Claude-on-contact-sheet instead (never blocks).
"""
import sys, os, time, argparse
from pathlib import Path

# Windows console defaults to cp1252 and chokes on arrows/unicode in the analysis text.
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir
SKILL = Path(__file__).resolve().parent.parent
PROMPT = (SKILL / "templates" / "prompts" / "gemini-segment-prompt.md").read_text(encoding="utf-8")

def analyse(client, model, video_path):
    from google.genai import types  # noqa
    f = client.files.upload(file=str(video_path))
    # wait until the uploaded file is ACTIVE
    for _ in range(60):
        f = client.files.get(name=f.name)
        state = getattr(f.state, "name", str(f.state))
        if state == "ACTIVE":
            break
        if state == "FAILED":
            raise RuntimeError(f"upload processing FAILED for {video_path}")
        time.sleep(2)
    resp = client.models.generate_content(model=model, contents=[f, PROMPT])
    try:
        client.files.delete(name=f.name)
    except Exception:
        pass
    return resp.text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--model", default="gemini-pro-latest")
    args = ap.parse_args()

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        print("[gemini] GEMINI_API_KEY not set -> FALL BACK to Claude-on-contact-sheet (stage 3 manual)."); sys.exit(2)
    try:
        from google import genai
    except ImportError:
        print("[gemini] google-genai not installed (pip install google-genai) -> use Claude fallback."); sys.exit(2)
    client = genai.Client(api_key=key)

    if args.file:
        print(f"[gemini] analysing {args.file} with {args.model} ...", file=sys.stderr)
        print(analyse(client, args.model, args.file)); return

    if not args.slug:
        print("usage: python gemini_describe.py <slug> | --file <path>"); sys.exit(1)
    import json
    proj = ROOT / args.slug
    segs = json.loads((proj / "segments.json").read_text())
    outdir = proj / "gemini-notes"; outdir.mkdir(exist_ok=True)
    for seg in segs:
        n = seg["n"]; vid = proj / "segments" / seg["file"]
        print(f"[gemini] seg {n:02d} -> {args.model}", file=sys.stderr)
        try:
            notes = analyse(client, args.model, vid)
        except Exception as e:
            print(f"[gemini] seg {n:02d} FAILED ({e}) -> use Claude-on-contact-sheet for this one.")
            continue
        (outdir / f"seg_{n:02d}.md").write_text(notes, encoding="utf-8")
        print(f"[gemini] wrote gemini-notes/seg_{n:02d}.md")
    print("[gemini] done. Cross-check on-screen TEXT against full-res gt frames before coding.")

if __name__ == "__main__":
    main()
