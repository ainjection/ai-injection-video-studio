# Encoded edit rules (the "director brain")

Each rule maps a measurable trigger to an edit. `auto:true` rules are mechanical and
safe to apply once approved; `auto:false` are taste calls that always want a human eye.
Sources: Descript short-form guide 2026, AIR Media-Tech retention editing, CapCut/Opus
auto-edit conventions.

| rule | trigger (measurable) | edit | auto | ties to house style rules |
|---|---|---|---|---|
| `cut-dead-air` | ffmpeg silencedetect: gap ≥0.8s @ -40dB | cut (keep 0.15s margin) | yes | — |
| `cut-filler` | whisper word ∈ {um, uh, like, so, basically…} ≥0.12s | cut | yes | — |
| `hook-in-first-15s` | Gemini hook_score < 7 | hook_fix in first 1–2s | no | frontload-motion (lead with motion in 1–2s) |
| `zoom-on-emphasis` | ebur128 momentary loudness peak ≥ median+σ, ≥4s apart **or** Gemini emphasis | zoom punch-in 1.12× ~1.6s | no | no Ken Burns (this is a hard cut-in, not a slow zoom) |
| `broll-on-nouns` | Gemini detects a concrete visual noun actually spoken | b-roll overlay | no | stock b-roll or a generated clip fills the slot |
| `caption-emphasis-on-payoff` | Gemini flags the payoff word of a beat | marker-sweep on that word | no | no text in white/cream boxes — overlay on art, outlined |
| `platform-reframe` | Gemini best-aspect ≠ source aspect | reframe (9:16 / 1:1 / 4:5) | no | portrait must reflow, not rescale |
| `music-swell-duck` | Gemini reveal/under-VO moment | swell on reveal / duck under VO | no | music ≥0.5; VO must dominate the mix |
| `max-static-shot` | (planned) no visual change for >Ns | insert cut/zoom/caption | no | keep a visual change every few seconds |

## Pacing guardrails (applied during assembly)
- Cap zooms at ~6–8 per clip — over-zooming reads as chaos, not energy.
- Never stack a zoom and a b-roll on the same beat.
- Hook is non-negotiable: <15s to land it or ~20% of retention is gone.

## Confidence policy
- silence/filler: high (0.7–0.95) — pure signal.
- loudness zoom: low (~0.55) — emphasis ≠ always punch-in worthy; that's why it's a taste call.
- gemini layer: medium (0.5–0.6) — semantic, model-dependent.

## What is deliberately NOT auto
Anything that changes meaning, tone, or brand look: hook rewrites, b-roll choice,
reframe, caption styling, music dynamics. The renderer never touches these without
`approved:true`.
