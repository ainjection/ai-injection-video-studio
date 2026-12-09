"""
yt-remix · word-level alignment of voiceover via Whisper.
Usage: python word_align.py <project_dir>
Reads voiceover/scene_NN.mp3 files, writes word_align/scene_NN.json each with
word-level timestamps so render captions can land on the spoken word.
"""
import glob, io, json, os, sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        print("usage: python word_align.py <project_dir>", file=sys.stderr)
        sys.exit(2)
    base = Path(sys.argv[1])
    vo_dir = base / "voiceover"
    out_dir = base / "word_align"
    out_dir.mkdir(exist_ok=True, parents=True)

    import whisper  # heavy import — only when actually called
    model = whisper.load_model("base")

    for mp3 in sorted(vo_dir.glob("scene_*.mp3")):
        name = mp3.stem
        out = out_dir / f"{name}.json"
        if out.exists():
            print(f"skip {name} (already aligned)")
            continue
        r = model.transcribe(str(mp3), word_timestamps=True, language="en")
        out.write_text(json.dumps(r, indent=2), encoding="utf-8")
        print(f"ok   {name} ({len(r.get('segments', []))} segments)")

if __name__ == "__main__":
    main()
