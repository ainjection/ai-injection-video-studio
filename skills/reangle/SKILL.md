---
name: reangle
description: Turn a YouTube video into an ORIGINAL repurposed script from a different angle. Paste a YouTube URL → pull the transcript → rewrite it as a brand-new, transformative script (new hook, title, chapters, b-roll cues, CTA) under a chosen angle. Use when the user says "reangle / repurpose this video / take this YouTuber's video and do my own version".
---

# ReAngle — YouTube video → original repurposed SCRIPT

Take any YouTube video, pull its transcript, and rewrite it as a **brand-new, original
script from a different angle** — the user's voice, the user's spin, not a reworded re-upload.
Output is a ready-to-record/VO script with a fresh hook, title, chapters, b-roll cues and CTA.

This is the SCRIPT-only stage. Once a script is approved, it can feed any video stack
(image-to-video generation, HyperFrames, a TTS voiceover, generated music) to become
a finished faceless video.

## The one hard rule: transformative, not theft
"Repurpose with a different angle" only stays YouTube-safe if the output is genuinely the user's
own take — a NEW thesis, NEW structure, NEW examples, NEW voice. NEVER:
- reword the original sentence-by-sentence,
- keep its exact running order,
- copy its hook or phrasing,
- present the source's claims as gospel without the user's own spin/critique.
The transcript is **research/raw material**, not a draft to paraphrase. If the result reads
like the same video with synonyms, it's wrong — throw it out and re-angle harder.

## PIPELINE
### 1. GRAB the transcript
Primary: **vidIQ MCP** — `vidiq_video_transcript` with the video id/URL (instant, no download).
Also pull `vidiq_video_stats` (views/title/hook) so we know WHY it worked.
Fallbacks if vidIQ has no transcript:
- `python scripts/fetch_transcript.py "<url>"` (yt-dlp auto-subs → plain text).
- No captions at all → download the audio with yt-dlp and transcribe it with Whisper / faster-whisper.

### 2. UNDERSTAND the source (write this out, briefly)
- Core thesis / promise in one line.
- The 3–6 key points/claims it makes.
- Its hook (first 5–10s) and why it earned the views (use the stats).
- The audience it was aimed at.

### 3. RE-ANGLE → produce the new script
Pick an angle (or the user names one). Presets:
| Angle | What it does |
|---|---|
| **Contrarian** | "Why they're wrong / what they missed" — argue the other side |
| **Beginner** | Strip jargon, explain it for total newcomers |
| **Apply-to-niche** | Take the idea and aim it at the user's own audience |
| **Hot-take / condensed** | The 90-second version with one strong opinion |
| **Myth-bust** | List the claims, verdict each (true/false/it-depends) |
| **"I tested it"** | First-person — tried it, here's what actually happened |
| **Year update** | What's changed since; what's now better/dead |

Then write the script with these REQUIRED sections (this is the output contract):
1. **TITLE** — 3 options, click-worthy, not clickbait-lying.
2. **HOOK** — first 5–10s spoken, must be *different* from the source's hook.
3. **SCRIPT BODY** — full spoken VO, in the user's voice (ask for a sample if unknown), broken into beats.
   Each beat gets a `[VISUAL: …]` cue (b-roll / screen-rec / generated shot / HyperFrames slide).
4. **CHAPTERS** — section list (becomes YouTube chapters at edit time).
5. **CTA** — the user's own links and offer. Describe paid products accurately; never call a paid community free.
6. **SOURCES NOTE** — one line crediting the original as inspiration (good practice; not in VO).

### 4. DELIVER
Save to `<work-dir>/reangle/<slug>/script.md` and show the user the title options + hook + first beats
(full script in the file). They approve → optionally feed the video stack.

## QUALITY CHECKS (before sending)
- Hook is NOT the source's hook (different opening line/idea).
- Running order differs from the source — the user's structure, not theirs.
- At least one original point/example/opinion the source didn't have.
- Voice matches the user's, not generic YouTuber.
- Every beat has a VISUAL cue (so it's build-ready).
- CTA present; paid products described as paid.
