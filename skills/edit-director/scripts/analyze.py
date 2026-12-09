#!/usr/bin/env python3
"""
edit-director / analyze.py  — Milestone 1: the "director brain".

Ingests one video and emits an approvable Edit Decision List (EDL):
  - editplan.json  (machine, conforms to schema/edl.schema.json)
  - editplan.md    (human approval checklist — tick/cross each edit)

Layers (each degrades gracefully if a dependency is missing):
  1. silence   — ffmpeg silencedetect  -> "cut" edits for dead air
  2. filler    — faster-whisper word timings -> "cut" edits for um/uh/like/so
  3. loudness  — ffmpeg ebur128 momentary loudness -> "zoom" punch-in on emphasis peaks
  4. gemini    — single native video pass -> hook critique, zoom targets, b-roll slots

NO rendering here. The renderer (milestone 2) consumes editplan.json and applies
only edits with approved:true. Until then every edit is approved:null.

Usage:
  python analyze.py <video> [--outdir DIR] [--now ISO] [--no-gemini] [--whisper-model small.en]

Keys (GEMINI_API_KEY / GOOGLE_API_KEY / GEMINI_MODEL) are read from a .env in the
current directory or next to this script (first match wins), then the environment.
Never hardcoded.
"""
import sys, os, re, json, subprocess, argparse, statistics, time

FILLERS = {"um", "uh", "erm", "ah", "like", "so", "basically", "literally",
           "actually", "you know", "i mean", "kind of", "sort of", "right"}

ENV_PATHS = [
    os.path.join(os.getcwd(), ".env"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),
]


def load_env_key(*names):
    """Return the first value found for any of `names` across the known .env files."""
    for p in ENV_PATHS:
        if not os.path.exists(p):
            continue
        try:
            for line in open(p, encoding="utf-8", errors="ignore"):
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                if k.strip() in names:
                    val = v.strip().strip('"').strip("'")
                    if val:
                        return val
        except Exception:
            pass
    for n in names:
        if os.environ.get(n):
            return os.environ[n]
    return None


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", path])
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


# ----------------------------------------------------------------------------- layers

def layer_silence(path, duration, threshold_db=-40, min_silence=0.8, margin=0.15):
    """Inverse of ffmpeg silencedetect -> cut edits for dead air."""
    r = run(["ffmpeg", "-hide_banner", "-i", path,
             "-af", f"silencedetect=noise={threshold_db}dB:d={min_silence}",
             "-f", "null", "-"])
    log = r.stderr
    starts = [float(m.group(1)) for m in re.finditer(r"silence_start:\s*([0-9.\-]+)", log)]
    ends = [float(m.group(1)) for m in re.finditer(r"silence_end:\s*([0-9.\-]+)", log)]
    edits = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else duration
        cut_s, cut_e = s + margin, e - margin
        if cut_e - cut_s < 0.25:
            continue
        edits.append({
            "type": "cut", "start": round(cut_s, 2), "end": round(cut_e, 2),
            "reason": f"{cut_e - cut_s:.1f}s of dead air / silence",
            "rule": "cut-dead-air", "auto": True,
            "confidence": 0.95, "source_layer": "silence", "params": {},
        })
    return edits


def layer_whisper(path, model_name="small.en"):
    """faster-whisper word-level timings. Returns (words, filler_edits, segments)."""
    try:
        from faster_whisper import WhisperModel
    except Exception as e:
        print(f"[whisper] skipped — faster_whisper not available: {e}", file=sys.stderr)
        return [], [], []
    m = WhisperModel(model_name, device="cpu", compute_type="int8")
    segs, _ = m.transcribe(path, beam_size=5, vad_filter=True, word_timestamps=True)
    words, segments = [], []
    for s in segs:
        segments.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
        for w in (s.words or []):
            words.append({"start": round(w.start, 2), "end": round(w.end, 2),
                          "word": w.word.strip()})
    filler_edits = []
    for w in words:
        token = re.sub(r"[^\w' ]", "", w["word"].lower()).strip()
        if token in FILLERS and (w["end"] - w["start"]) >= 0.12:
            filler_edits.append({
                "type": "cut", "start": w["start"], "end": w["end"],
                "reason": f'filler word "{token}"',
                "rule": "cut-filler", "auto": True, "confidence": 0.7,
                "source_layer": "filler", "params": {}, "transcript": token,
            })
    return words, filler_edits, segments


def layer_loudness(path, words, duration, min_gap=4.0):
    """ebur128 momentary loudness -> zoom punch-in on emphasis peaks (snapped to a word)."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
             "-filter_complex", "ebur128=metadata=1", "-f", "null", "-"])
    pts = re.findall(r"t:\s*([0-9.]+)\s+TARGET:[^M]*M:\s*(-?[0-9.]+)", r.stderr)
    samples = [(float(t), float(m)) for t, m in pts if float(m) > -70]
    if len(samples) < 8:
        return []
    levels = [m for _, m in samples]
    med = statistics.median(levels)
    try:
        spread = statistics.pstdev(levels)
    except Exception:
        spread = 3.0
    thresh = med + max(1.5, spread)  # peaks meaningfully above the median
    edits, last_t = [], -999
    for t, lvl in samples:
        if lvl >= thresh and (t - last_t) >= min_gap and t < duration - 1.0:
            ctx = next((w["word"] for w in words if w["start"] <= t <= w["end"]), None)
            edits.append({
                "type": "zoom", "start": round(t, 2), "end": round(min(t + 1.6, duration), 2),
                "reason": "vocal emphasis peak — punch-in to draw the eye"
                          + (f' on "{ctx}"' if ctx else ""),
                "rule": "zoom-on-emphasis", "auto": False, "confidence": 0.55,
                "source_layer": "loudness",
                "params": {"scale": 1.12, "focus": "center"},
            })
            last_t = t
    return edits[:8]  # don't over-zoom


def layer_gemini(path, duration, model=None):
    """One native video pass: hook critique + zoom targets + b-roll slots + reframe."""
    key = load_env_key("GEMINI_API_KEY", "GOOGLE_API_KEY")
    if not key:
        print("[gemini] skipped — no GEMINI_API_KEY/GOOGLE_API_KEY in .env or environment", file=sys.stderr)
        return None
    try:
        from google import genai
        from google.genai import types
    except Exception as e:
        print(f"[gemini] skipped — google-genai not available: {e}", file=sys.stderr)
        return None
    model = model or load_env_key("GEMINI_MODEL") or "gemini-2.0-flash"
    client = genai.Client(api_key=key)
    f = client.files.upload(file=path)
    for _ in range(60):
        if f.state.name == "ACTIVE":
            break
        time.sleep(2)
        f = client.files.get(name=f.name)
    prompt = """You are a senior short-form video editor. Watch this clip start to finish.
Return ONLY valid minified JSON (no markdown fence), shape:
{
 "hook_score": <0-10 strength of the first 3 seconds>,
 "hook_note": "<one sentence: what's weak/strong about the open>",
 "hook_fix": "<concrete first-1-2s change, or empty string if hook is strong>",
 "reframe_ratio": "<9:16 | 1:1 | 4:5 | 16:9 — best aspect for this content>",
 "zooms":  [{"t": <sec>, "on": "<what to punch in on>", "why": "<short>"}],
 "broll":  [{"t": <sec>, "query": "<concrete b-roll to overlay>", "duration": <sec>, "why": "<short>"}],
 "captions": [{"t": <sec>, "word": "<the payoff word to emphasise>", "why": "<short>"}],
 "music": {"action": "<swell|duck|none>", "t": <sec>, "why": "<short>"}
}
Rules: zooms only on genuine emphasis (max 6). b-roll only on concrete visual nouns actually said. Timestamps in seconds from clip start."""
    try:
        resp = client.models.generate_content(
            model=model,
            contents=[types.Part.from_uri(file_uri=f.uri, mime_type="video/mp4"), prompt],
        )
        raw = resp.text.strip()
        raw = re.sub(r"^```(json)?|```$", "", raw, flags=re.MULTILINE).strip()
        data = json.loads(raw)
    except Exception as e:
        print(f"[gemini] analysis failed: {e}", file=sys.stderr)
        data = None
    try:
        client.files.delete(name=f.name)
    except Exception:
        pass
    return data


def gemini_to_edits(g, duration):
    edits = []
    if not g:
        return edits
    if g.get("hook_fix"):
        edits.append({"type": "hook_fix", "start": 0.0, "end": 2.0,
                      "reason": g.get("hook_note", "weak hook"),
                      "rule": "hook-in-first-15s", "auto": False, "confidence": 0.6,
                      "source_layer": "gemini", "params": {"suggestion": g["hook_fix"]}})
    if g.get("reframe_ratio"):
        edits.append({"type": "reframe", "start": 0.0, "end": duration,
                      "reason": f"reframe to {g['reframe_ratio']} for platform fit",
                      "rule": "platform-reframe", "auto": False, "confidence": 0.5,
                      "source_layer": "gemini", "params": {"ratio": g["reframe_ratio"]}})
    for z in g.get("zooms", []):
        t = float(z.get("t", 0))
        edits.append({"type": "zoom", "start": round(t, 2), "end": round(min(t + 1.6, duration), 2),
                      "reason": f"{z.get('why','emphasis')} — punch-in on {z.get('on','')}".strip(),
                      "rule": "zoom-on-emphasis", "auto": False, "confidence": 0.6,
                      "source_layer": "gemini", "params": {"scale": 1.12, "focus": z.get("on", "center")}})
    for b in g.get("broll", []):
        t = float(b.get("t", 0))
        dur = float(b.get("duration", 2.5))
        edits.append({"type": "broll", "start": round(t, 2), "end": round(min(t + dur, duration), 2),
                      "reason": b.get("why", "concrete visual noun — overlay b-roll"),
                      "rule": "broll-on-nouns", "auto": False, "confidence": 0.55,
                      "source_layer": "gemini", "params": {"query": b.get("query", ""), "duration": dur}})
    for c in g.get("captions", []):
        t = float(c.get("t", 0))
        edits.append({"type": "caption_emphasis", "start": round(t, 2), "end": None,
                      "reason": f"emphasise payoff word: {c.get('why','')}".strip(),
                      "rule": "caption-emphasis-on-payoff", "auto": False, "confidence": 0.55,
                      "source_layer": "gemini", "params": {"word": c.get("word", ""), "style": "marker-sweep"}})
    mu = g.get("music") or {}
    if mu.get("action") and mu["action"] != "none":
        edits.append({"type": "music", "start": round(float(mu.get("t", 0)), 2), "end": None,
                      "reason": mu.get("why", "music dynamics"),
                      "rule": "music-swell-duck", "auto": False, "confidence": 0.5,
                      "source_layer": "gemini",
                      "params": {"action": mu["action"], "level": 0.5}})
    return edits


# ----------------------------------------------------------------------------- assembly

def attach_transcript(edits, words):
    for e in edits:
        if e.get("transcript") or not words or e.get("end") is None:
            continue
        spoken = [w["word"] for w in words if w["start"] >= e["start"] - 0.3 and w["end"] <= e["end"] + 0.3]
        if spoken:
            e["transcript"] = " ".join(spoken)[:160]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--outdir", default=None)
    ap.add_argument("--now", default="", help="ISO timestamp from caller (script has no clock)")
    ap.add_argument("--no-gemini", action="store_true")
    ap.add_argument("--whisper-model", default="small.en")
    args = ap.parse_args()

    src = os.path.abspath(args.video)
    if not os.path.exists(src):
        print(f"ERROR: not found: {src}", file=sys.stderr)
        sys.exit(1)
    outdir = args.outdir or os.path.join(os.path.dirname(src), "edit-director")
    os.makedirs(outdir, exist_ok=True)

    duration = probe_duration(src)
    print(f"[1/4] duration {duration:.1f}s", file=sys.stderr)

    silence = layer_silence(src, duration)
    print(f"[2/4] silence -> {len(silence)} cuts", file=sys.stderr)

    words, filler, segments = layer_whisper(src, args.whisper_model)
    print(f"[3/4] whisper -> {len(words)} words, {len(filler)} filler cuts", file=sys.stderr)

    loud = layer_loudness(src, words, duration)
    g = None if args.no_gemini else layer_gemini(src, duration)
    g_edits = gemini_to_edits(g, duration)
    print(f"[4/4] loudness -> {len(loud)} zooms | gemini -> {len(g_edits)} edits", file=sys.stderr)

    edits = silence + filler + loud + g_edits
    edits.sort(key=lambda e: (e["start"], e["type"]))
    for i, e in enumerate(edits, 1):
        e["id"] = f"e{i:03d}"
        e["approved"] = None
        e.setdefault("confidence", round(e.get("confidence", 0.5), 2))
    attach_transcript(edits, words)

    cut_secs = sum((e["end"] - e["start"]) for e in edits if e["type"] == "cut" and e.get("end"))
    summary = {
        "cuts": sum(1 for e in edits if e["type"] == "cut"),
        "zooms": sum(1 for e in edits if e["type"] == "zoom"),
        "broll": sum(1 for e in edits if e["type"] == "broll"),
        "caption_emphasis": sum(1 for e in edits if e["type"] == "caption_emphasis"),
        "hook_score": (g or {}).get("hook_score", None),
        "hook_note": (g or {}).get("hook_note", ""),
        "estimated_final_duration": round(max(0.0, duration - cut_secs), 1),
    }
    edl = {
        "source": src, "duration": round(duration, 2), "generated": args.now,
        "summary": summary, "edits": edits,
    }

    json_path = os.path.join(outdir, "editplan.json")
    json.dump(edl, open(json_path, "w", encoding="utf-8"), indent=2)
    md_path = os.path.join(outdir, "editplan.md")
    open(md_path, "w", encoding="utf-8").write(render_md(edl))

    # also drop the transcript for reference
    if segments:
        open(os.path.join(outdir, "transcript.txt"), "w", encoding="utf-8").write(
            "\n".join(f'[{s["start"]:6.1f}] {s["text"]}' for s in segments))

    print(json.dumps({"editplan": json_path, "checklist": md_path,
                      "edits": len(edits), "summary": summary}))


def render_md(edl):
    s = edl["summary"]
    L = [f"# Edit Plan — {os.path.basename(edl['source'])}", "",
         f"- Source: `{edl['source']}`",
         f"- Duration: **{edl['duration']:.1f}s** → est. final **{s['estimated_final_duration']}s**",
         f"- Hook score: **{s['hook_score']}/10** — {s['hook_note']}" if s.get("hook_score") is not None else "- Hook score: (no Gemini pass)",
         f"- Proposed: {s['cuts']} cuts · {s['zooms']} zooms · {s['broll']} b-roll · {s['caption_emphasis']} caption hits",
         "", "> Tick `[x]` to approve, leave `[ ]` to reject. Then the renderer applies only approved edits.", ""]
    for e in edl["edits"]:
        rng = f'{e["start"]:.1f}s' + (f'–{e["end"]:.1f}s' if e.get("end") else "")
        auto = "auto" if e["auto"] else "taste"
        line = f'- [ ] **{e["id"]}** `{e["type"]}` `{rng}` ({auto}, {int(e["confidence"]*100)}%) — {e["reason"]}'
        if e.get("transcript"):
            line += f'\n      > “{e["transcript"]}”'
        L.append(line)
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
