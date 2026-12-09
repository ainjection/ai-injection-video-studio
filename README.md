# AI Injection Video Studio

Claude Code skills for making short-form and AI video: jury review, quality pass, hooks, beat-synced music videos, Google Flow reference and start/end-frame workflows, and faceless book shorts.

## Who it's for

Creators, authors and small teams who make TikToks, Reels and Shorts with Claude Code and AI video tools, and want a repeatable process instead of one-off prompts: a hook that has already worked, a script that reads cold, renders that are checked frame by frame, and a harsh independent review before anything ships.

## Skills

| Skill | What it does | Needs |
|---|---|---|
| `hook-engine` | Writes 5 scroll-stopping hook options (spoken line, on-screen text, first frame) from a pattern library. | Nothing extra |
| `video-quality-pass` | Prompt grammar for cinematic AI video, model routing, and a mandatory anti-slop post pass (grade, grain, sound, motion). | ffmpeg; any AI video model (paid) |
| `video-jury` | An independent subagent scores a finished video on 7+ dimensions and lists timecoded fixes; two rounds, pass mark 7. | ffmpeg |
| `book-shorts` | Faceless vertical book shorts for any author: adapted proven hook, locked script, voiceover, word-by-word captions, safe-zone audit, cover and tracked post links. Ships its own `kit/`. | Python 3, ffmpeg, Node + HyperFrames, faster-whisper, Pillow, numpy, Playwright; a TTS voice such as ElevenLabs (paid); optional vidIQ (paid) |
| `beat-music-video` | Beat grid, downbeat cut plan and a HyperFrames 9:16 music video with beat kick, punch cuts, lyrics and end card. | Python 3 + numpy, ffmpeg, Node + HyperFrames; Google Flow video (paid); uses the book-shorts kit |
| `reference-to-omni` | Recreates a reference video in Google Flow Omni: beat map, screenshot keyframes, one start+end shot per beat, new score and SFX, optional side-by-side. | Python 3, ffmpeg; Google Flow (paid) |
| `flow-start-end-frame-video` | Step-by-step for a Google Flow video from a start frame and an end frame image. | Google Flow (paid); a browser |
| `flow-video-reference` | Step-by-step for using a video clip as a Flow ingredient, e.g. to restyle a clip. | Google Flow (paid); a browser |

The Flow skills describe the clicks in the Flow web UI. Do them by hand, let Claude drive your browser with a browser-automation tool, or wire them into your own automation. Every skill asks for the prompt and cost to be confirmed with you before any paid generation.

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

## Requirements

Tools:
- Python 3 with `numpy`, `Pillow`, `faster-whisper` and `playwright` (`pip install numpy pillow faster-whisper playwright`, then `playwright install chromium`)
- ffmpeg and ffprobe on your PATH
- Node.js 18+ for [HyperFrames](https://hyperframes.heygen.com) (`npx hyperframes`)
- Fonts for the templates: Fraunces and Nunito from Google Fonts (OFL), placed where each skill says

Paid services (only needed for the skills that use them):
- Google Flow / Omni / Veo video generation (paid credits)
- A TTS voice service such as ElevenLabs (paid)
- vidIQ, for finding outlier videos to adapt hooks from (paid, optional)
- Any other AI video model you route to (Kling, Seedance, Higgsfield and similar are paid)

## Credits

- `video-jury` is adapted from the `rubric.md` in [Vincentwei1021/mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) (MIT).
- `beat-music-video/scripts/beats.py`, `cuts.py` and `sfx_mix.py` are from [makevoid/motion-graphics-music-video-skill](https://github.com/makevoid/motion-graphics-music-video-skill) (MIT, Copyright (c) 2026 makevoid). The licence is kept in `skills/beat-music-video/scripts/LICENSE-makevoid-MIT.txt`.
- `book-shorts` takes ideas (adapt proven hooks, lock the script, safe zones, word-by-word captions, a graphics library) from the Shortify short-form video guide. No text or code was copied.

## Licence

MIT, see [LICENSE](LICENSE). Third-party files keep their own licences as listed above.

---

Built by AI Injection. If you want to see how these skills are used day to day, and pick up more Claude Code workflows for content and video, join the AI Injection community on Skool: https://www.skool.com/ai-injection-4241
