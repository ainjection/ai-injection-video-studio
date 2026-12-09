# AI Injection Video Studio

Claude Code skills for making short-form and AI video: hooks, prompt writing for Seedance, Kling and Google Flow, camera control, start/end-frame and reference workflows, edit plans, reels, remixes, music videos, faceless book shorts, a prompt pre-flight check, a quality pass and a harsh jury review.

## What it makes

| | |
|---|---|
| ![Barnaby Goes to School](assets/v-barnaby-school.jpg) | ![Hugo Rescues a Cat](assets/v-hugo-cat.jpg) |
| Frames from our 3D children's bus film "Barnaby Goes to School", Seedance shots written the `seedance-styles` way. | "Hugo Rescues a Cat", same series and method (`seedance-styles`). |
| ![Arthur Gets a Flat Tyre](assets/v-arthur-tyre.jpg) | ![Skeleton Shuffle music video](assets/v-skeleton-mv.jpg) |
| "Arthur Gets a Flat Tyre", same series and method (`seedance-styles`). | "The Skeleton Shuffle", a beat-synced 9:16 music video with lyrics and book end card (`beat-music-video`). |
| ![Pumpkin patch start and end frame clip](assets/v-pumpkin-startend.jpg) | ![Colouring book short](assets/v-book-short.jpg) |
| A 10-second Flow Omni shot made from an approved start frame and end frame (`flow-start-end-frame-video`). | A faceless colouring-page short for one of our books (`book-shorts`). |
| ![Lego restyle](assets/v-lego-restyle.jpg) | ![Halloween colouring book promo](assets/v-lemo.jpg) |
| Top row: our original clip. Bottom row: the same clip restyled as Lego using the video as a Flow ingredient (`flow-video-reference`). | Promo film for our Halloween grayscale colouring book, built in code and checked before release (`video-jury`). |

## Who it's for

Creators, authors and small teams who make TikToks, Reels, Shorts and short films with Claude Code and AI video tools, and want a repeatable process instead of one-off prompts: a hook that has already worked, prompts that hold a character and a style, a cost check before anything paid runs, renders that are checked frame by frame, and a harsh independent review before anything ships.

## Skills

**Plan and write**

| Skill | What it does | Needs |
|---|---|---|
| `hook-engine` | Writes 5 scroll-stopping hook options (spoken line, on-screen text, first frame) from a pattern library. | Nothing extra |
| `reangle` | Turns a YouTube video into an original script from a different angle: new hook, title, chapters, b-roll cues and call to action. | yt-dlp; a transcript source (captions or local Whisper) |
| `seedance-styles` | Structured Seedance 2.0 / Higgsfield prompt format (format, subject, image binding, logic rule, timecoded shot list), eight style presets and model-behaviour rules. | Seedance via Higgsfield or Dreamina (paid) |
| `seedance-aspect-convert` | The exact Seedance prompt to rebuild a finished clip between 16:9 and 9:16 without cropping or black bars. | Seedance 2.0/2.5 (paid) |
| `kling4-higgsfield` | Kling 4.0 on Higgsfield: modes, settings, measured costs, strengths, weaknesses and how to prompt it. | Higgsfield (paid) |
| `prompt-lint` | Pre-flight check for image and video prompts against known failures (filter trigger words, garbled text, banned settings) before any credit is spent. Rules live in an editable JSON file. | Python 3 |

**Generate**

| Skill | What it does | Needs |
|---|---|---|
| `flow-image-craft` | How to write image prompts and change-only edit prompts for Google Flow (Nano Banana): cast plates, location plates, thumbnails. | Google Flow (image models currently use no Flow credits) |
| `flow-start-end-frame-video` | Step-by-step for a Flow video from a start frame and an end frame image. | Google Flow (paid); a browser |
| `flow-agent-start-end-video` | The same result through Flow Agent mode: attach start and end images as ingredients and describe the motion. | Google Flow (paid); a browser |
| `flow-video-reference` | Use a video clip as a Flow ingredient, for example to restyle a clip as Lego or 2D cartoon. | Google Flow (paid); a browser |
| `flow-camera-control` | Drives the camera of a Flow Omni clip with a grey "pill" guide clip plus a character reference (orbit, crane, push-in, follow, reveal). | Google Flow (paid); the pill clips from the credited repo |
| `reference-to-omni` | Recreates a reference video in Flow Omni: beat map, screenshot keyframes, one start+end shot per beat, new score and SFX. | Python 3, ffmpeg; Google Flow (paid) |
| `micro-drama` | A vertical talking micro drama with a cliffhanger: script, cast sheets, stills, Omni clips, voices, captions and music. | ChatGPT image generation or similar; Google Flow (paid); ffmpeg |
| `runpod-h3` | MiniMax H3 image-to-video with sound (up to 15 s) on a throwaway RunPod GPU; the pod is always deleted at the end. Scripts included. | Python 3; RunPod account and API key (paid, a few pence per clip) |

**Edit and build**

| Skill | What it does | Needs |
|---|---|---|
| `edit-director` | Watches a raw clip and writes an approvable edit decision list: cuts, punch-ins, b-roll slots, caption emphasis, reframes and music notes, each with a reason. Does not render. | Python 3, ffmpeg, faster-whisper; Gemini API key (paid beyond the free tier) |
| `viral-reel-editor` | Raw talking-head clip to a finished 9:16 reel, driven by the transcript: filler cut, grade, reframe, word-by-word captions, overlays. | Python 3, ffmpeg, Whisper, rembg; Baloo 2 font (OFL) |
| `yt-remix` | YouTube URL to a full remix: download, transcribe, classify the style, rewrite in your voice, generate visuals, render with motion and word-synced captions. Gated at every paid step. | yt-dlp, ffmpeg, Whisper, Node + HyperFrames; Higgsfield (paid); edge-tts or ElevenLabs (paid) |
| `vidkit` | Recreates a reference brand or product video as re-editable Remotion code: scene detection, contact sheets, motion analysis, code, grade-and-refine loop, reusable templates. | Node + Remotion, Python 3, ffmpeg; Gemini API key (paid beyond the free tier) |
| `motion-sound-kit` | Motion rules with exact numbers (easing, springs, stagger, holds, type, colour) for GSAP in HyperFrames, plus where to place whooshes, pops, risers and beds. | HyperFrames; your own sound-effects library |
| `book-shorts` | Faceless vertical book shorts: adapted proven hook, locked script, voiceover, word-by-word captions, safe-zone audit, cover and tracked links. Ships its own `kit/`. | Python 3, ffmpeg, Node + HyperFrames, faster-whisper, Pillow, numpy, Playwright; a TTS voice such as ElevenLabs (paid); optional vidIQ (paid) |
| `beat-music-video` | Beat grid, downbeat cut plan and a HyperFrames 9:16 music video with beat kick, punch cuts, lyrics and end card. | Python 3 + numpy, ffmpeg, Node + HyperFrames; Google Flow video (paid); uses the book-shorts kit |
| `notebook-skool` | Turns a NotebookLM notebook into a lesson pack: chalk-style PDF slide deck, vertical reel with voiceover, and a classroom post. | notebooklm-py, Python 3, ffmpeg, edge-tts; optional Blotato for scheduling (paid) |

**Check**

| Skill | What it does | Needs |
|---|---|---|
| `video-quality-pass` | Prompt grammar for cinematic AI video, model routing, and a mandatory anti-slop post pass (grade, grain, sound, motion). | ffmpeg; any AI video model (paid) |
| `video-jury` | An independent subagent scores a finished video on 7+ dimensions and lists timecoded fixes; two rounds, pass mark 7. | ffmpeg |

The Flow skills describe the clicks in the Flow web UI. Do them by hand, let Claude drive your browser with a browser-automation tool, or wire them into your own automation. Every skill that can spend money tells Claude to send you the prompt and the cost and wait for an explicit go before any paid generation.

## Install

Copy the skill folders into your Claude Code skills folder, then restart Claude Code.

macOS / Linux:

```sh
git clone <this-repo-url> ai-injection-video-studio
mkdir -p ~/.claude/skills
cp -r ai-injection-video-studio/skills/* ~/.claude/skills/
```

Windows (PowerShell):

```powershell
git clone <this-repo-url> ai-injection-video-studio
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force .\ai-injection-video-studio\skills\* "$HOME\.claude\skills\"
```

Copy `book-shorts` along with `beat-music-video`: the music video build reuses the book-shorts kit (or set `BOOK_SHORTS_KIT` to its `kit` folder).

## Tools used

Several skills here generate images and video through Higgsfield. [Get Higgsfield here](https://higgsfield.ai?fpr=robert-284fc7). New accounts through this link can get a discount.

The `runpod-h3` skill rents a GPU on RunPod. [Get RunPod here](https://runpod.io?ref=t76nwx23).

Voiceovers use ElevenLabs. [Get ElevenLabs here](https://try.elevenlabs.io/adatdnwpkcbo).

Affiliate disclosure: these are affiliate links. We may earn a commission if you sign up, at no extra cost to you.

## Requirements

Tools:
- Python 3 with `numpy`, `Pillow`, `faster-whisper`, `google-genai` and `playwright` (`pip install numpy pillow faster-whisper google-genai playwright`, then `playwright install chromium`)
- ffmpeg and ffprobe on your PATH; yt-dlp for the skills that start from a URL
- Node.js 18+ for [HyperFrames](https://hyperframes.heygen.com) (`npx hyperframes`) and for Remotion (`vidkit`)
- Fonts: Fraunces, Nunito and Baloo 2 from Google Fonts (OFL), placed where each skill says. No fonts or sound files are bundled.

Paid services (only needed for the skills that use them):
- Google Flow / Omni / Veo video generation (paid credits; Flow image models currently cost no credits)
- Higgsfield for Seedance, Kling and image models (paid credits)
- RunPod GPU time for `runpod-h3` (paid, pay as you go)
- Gemini API for `edit-director` and `vidkit` (free tier, then paid)
- A TTS voice service such as ElevenLabs (paid); edge-tts is a free alternative
- vidIQ (paid, optional) and Blotato (paid, optional)

API keys are read from your environment (for example `GEMINI_API_KEY`, `RUNPOD_API_KEY`). None are included.

## Credits

- `video-jury` is adapted from the `rubric.md` in [Vincentwei1021/mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) (MIT).
- `beat-music-video/scripts/beats.py`, `cuts.py` and `sfx_mix.py` are from [makevoid/motion-graphics-music-video-skill](https://github.com/makevoid/motion-graphics-music-video-skill) (MIT, Copyright (c) 2026 makevoid). The licence is kept in `skills/beat-music-video/scripts/LICENSE-makevoid-MIT.txt`.
- `book-shorts` takes ideas (adapt proven hooks, lock the script, safe zones, word-by-word captions, a graphics library) from the Shortify short-form video guide. No text or code was copied.
- `flow-image-craft` is distilled from banana-claude by AgriciDaniel (MIT); the licence is kept in `skills/flow-image-craft/references/LICENSE-banana-claude-MIT.txt`.
- `flow-camera-control` adapts the pill-clip idea and move library from [sirioberati/ai-filmmaking-camera-control-seedance-2-5](https://github.com/sirioberati/ai-filmmaking-camera-control-seedance-2-5) (MIT) to Google Flow.
- `motion-sound-kit` is adapted from [whaleyxbt/claude-motion](https://github.com/whaleyxbt/claude-motion) (MIT); the licence is kept in `skills/motion-sound-kit/LICENSE-claude-motion-MIT.txt`.
- `kling4-higgsfield` summarises public reviews and Higgsfield's published pricing alongside our own measured costs.

## Licence

MIT, see [LICENSE](LICENSE). Third-party files keep their own licences as listed above.

---

Built by AI Injection. If you want to see how these skills are used day to day, and pick up more Claude Code workflows for content and video, join the AI Injection community on Skool: https://www.skool.com/ai-injection-4241
