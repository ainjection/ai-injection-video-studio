#!/usr/bin/env python3
"""Fallback transcript grabber for ReAngle when vidIQ has no transcript.
Uses yt-dlp auto-subs (no full video download) -> plain text to stdout.

Usage: python fetch_transcript.py "https://www.youtube.com/watch?v=XXXX"
Requires: yt-dlp on PATH (pip install yt-dlp). Primary path is the vidIQ MCP tool.
"""
import sys, subprocess, tempfile, os, glob, re, html

def srt_vtt_to_text(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    lines = []
    for ln in txt.splitlines():
        s = ln.strip()
        if not s or s == "WEBVTT" or "-->" in s or s.isdigit():
            continue
        s = re.sub(r"<[^>]+>", "", s)          # strip vtt inline tags
        s = html.unescape(s)
        lines.append(s)
    # de-dupe consecutive repeats (auto-subs roll lines)
    out = []
    for s in lines:
        if not out or out[-1] != s:
            out.append(s)
    return " ".join(out)

def main():
    if len(sys.argv) < 2:
        print("usage: fetch_transcript.py <youtube_url>", file=sys.stderr); sys.exit(2)
    url = sys.argv[1]
    d = tempfile.mkdtemp(prefix="reangle_")
    cmd = [
        "yt-dlp", "--skip-download", "--write-auto-sub", "--write-sub",
        "--sub-lang", "en.*", "--sub-format", "vtt/srt",
        "-o", os.path.join(d, "%(id)s.%(ext)s"), url,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    subs = glob.glob(os.path.join(d, "*.vtt")) + glob.glob(os.path.join(d, "*.srt"))
    if not subs:
        sys.stderr.write(r.stderr or "no subtitles found\n")
        sys.stderr.write("No captions on this video — download the audio and transcribe it with Whisper.\n")
        sys.exit(1)
    print(srt_vtt_to_text(subs[0]))

if __name__ == "__main__":
    main()
