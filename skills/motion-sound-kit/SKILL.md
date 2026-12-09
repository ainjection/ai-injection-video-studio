---
name: motion-sound-kit
description: Motion-design rules with exact numbers (easing, springs, stagger, reading holds, type, colour, texture, continuity) translated to GSAP for HyperFrames, plus a sound-effects placement guide for a code-made library of whooshes, pops, clicks, chimes, risers, impacts, pencil scratches and pad beds. Use when animating or polishing any HyperFrames / canvas motion piece, Short, carousel or explainer, and whenever a video needs sound effects.
---

# Motion + sound kit

Adapted from github.com/whaleyxbt/claude-motion (MIT licence, by whaleyxbt). Their pipeline is Remotion; ours is
HyperFrames (+ GSAP) and canvas render(t), so the numbers below are translated to GSAP. House rules still win: HyperFrames standard, VO on every video, music >= 0.5,
no Ken Burns, no text in white boxes, first frame = the full picture (it is the thumbnail).

## 1. Easing (GSAP)

| Use | Their cubic-bezier | GSAP |
|---|---|---|
| Entrances, reveals, anything arriving | (0.16, 1, 0.3, 1) | `expo.out` (closest), or `CustomEase.create("in","0.16,1,0.3,1")` |
| Exits: leave fast, don't linger | (0.6, 0, 0.9, 0.35) | `power3.in` |
| Moves between two states (flip, dock, morph) | (0.65, 0, 0.35, 1) | `power3.inOut` |
| A value that lands with a tiny overshoot | (0.55, 0, 0.2, 1.12) | `back.out(1.2)` |

Linear (`none`) only for continuous motion: rotation, drift, grain, ticking hands.

## 2. Springs -> GSAP

| Feel | Spring (damping/stiffness/mass) | GSAP stand-in |
|---|---|---|
| Default settle (UI entering) | 14 / 140 / 0.8 | `back.out(1.4)`, 0.6-0.8 s |
| Heavy, calm (big panels) | 15-20 / 140-240 / 0.6-1 | `power4.out`, 0.9-1.2 s |
| Knob / notch snapping to a step | 12 / 190 / 0.75 | `back.out(2)`, 0.35 s |
| Pop (badge, callout, success dot) | 9-11 / 200-230 / 0.7 | `back.out(2.6)`, 0.4-0.5 s |
| Elastic accent: ONE hero moment per video | 8 / 200 | `elastic.out(1, 0.45)` |

## 3. Timing

- Stagger: words ~0.09 s, list items / chips 0.2-0.25 s, dots / rings ~0.06 s.
- Word reveal ~0.8 s: slide up out of a clip mask with a slight tilt.
- Exits are about half an entrance (0.35-0.55 s vs 0.7-1.25 s) and use the exit ease.
- Overlap scenes: the next scene starts drawing on before the last one has fully left. Hard gaps read as "loading".
- Typing: ~0.035 s per character; caret blinks ~2.4 Hz when idle.
- Reading holds after text settles: >= 1 s for a short phrase, +0.25 s per word beyond three, >= 2 s for the final hook.
  When in doubt, hold longer and animate less. Text must not move while it is meant to be read.

## 4. Type, colour, texture, continuity

- Max three font families; display type big (~138 px on a 1080 canvas), tracking -0.02em, line-height 1.
- One accent colour, and it MEANS something (the answer, the change, the winner). If everything is accent, nothing is.
- One accent word per line carries the point.
- Phone test: at 360 px wide the key message must still read (check the contact sheet scaled down).
- Nothing dead-still: subtle grain (opacity ~0.09), a slow drifting grid/glow, idle elements breathe.
- Prefer persistent objects that travel through scenes over cuts; transitions motivated by something on screen,
  never generic wipes. One hero moment per video; build to it.
- Safe area: keep content ~60 px from the edges. Frame 0 never empty or black.

## 5. Sound effects

The table below assumes a small library of code-made effects (48 kHz stereo WAV, peak -3 dBFS, synthesised so no licences;
the library and engine are not included in this repo: build your own or use any licensed SFX pack with similar names):
whoosh-in-short / -in-long / -out / -swipe, pop-low / -mid / -high, click-ui / -soft, tick, blip-C/E/G/high-C,
chime-success-Cmaj, chime-soft-Fmaj, riser-2s / -4s, impact-hero, scratch-pencil-1s / -3s, keystroke,
pad-bed-20s-Cmaj.

In HyperFrames: `<audio data-start="1.20" data-duration="0.5" data-track-index="8" src="pop-mid.wav" data-volume="0.15">`
(copy the file into the project folder).

| On screen | Sound | Volume |
|---|---|---|
| Word / line reveal | whoosh-in-short, then a blip on the landing | 0.1-0.2 |
| Badge, chip, callout pops in | pop-low -> mid -> high across a sequence (pitch rises with progress) | 0.1-0.2 |
| Control snaps / page turn / step | click-ui or tick | 0.08-0.15 |
| Pencil or line drawing itself | scratch-pencil | 0.1-0.2 |
| Build-up | riser, ending exactly on the hit (one per video) | 0.25-0.35 |
| Success / payoff | chime-success-Cmaj | 0.2-0.3 |
| Hero transition | whoosh-in-long into impact-hero (one per video) | 0.25-0.35 |

Accent, don't narrate: not every motion needs a sound; continuous motion stays silent. Keep tonal sounds in one key
(the library is C major). Sound effects sit UNDER the voiceover: duck or keep them short where VO speaks.

**Custom sounds / a full scored mix:** a small pure-Python (stdlib) engine works well: a cue sheet per video with a
`score(mix, timeline)` function that places synthesised sounds at timeline times (pops, typing runs, stereo pad chords),
rendered to one WAV and mastered to -14 LUFS with true peak <= -2 dBFS. Mux it once at the end of the render.

## 6. Self-review (we already do this; keep doing it)

Render, then a contact sheet with one timestamped frame per beat; check collisions, clipping, holds, safe area,
phone readability, morphing; fix; then one more pass. Never report done before looking at the frames.
