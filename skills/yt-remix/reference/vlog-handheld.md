# Style recipe · vlog-handheld (STUB — needs first-source validation)

For first-person handheld vlog content — travel, day-in-the-life, behind-the-scenes. Single creator, casual tone, location-driven cuts.

## Tells

- First-person camera (handheld or chest-mount), wobble visible
- Location cuts every 5-15s
- Casual captions, often platform-native (CapCut subtitle style)
- Background ambience or upbeat royalty-free music
- Voiceover is conversational, often recorded after-the-fact over B-roll

## Proposed recipe — NOT YET VALIDATED

This is the hardest style to remix because the source's value is largely **the location footage itself**. Two paths:

### Path A · Persona-led vlog (an AI persona or the user's avatar)

- Use Higgsfield to generate location-themed photos (the persona in Paris, at a cafe, etc.)
- Each "cut" = a Higgsfield gen with the persona's reference image
- Casual captions overlaid in CapCut-style font (default Sans Serif, white with black outline)
- Voiceover via edge-tts or the persona's voice clone

### Path B · No persona, scenery only

- Higgsfield landscape/scenery gens for each location beat
- Caption-led: text carries the narrative
- Closer to kinetic-typography hybrid

### Render

- Resolution: usually vertical 1080×1920 (vlogs default to mobile-first)
- ffmpeg per-scene with overlay + caption burn
- Music bed: royalty-free track from Pixabay/Bensound, ducked under VO

### Open questions

- Does the user want to remix vlogs at all?
- If yes, which persona handles it by default (lifestyle vs tech)?
- How much wobble/handheld-feel motion to add to AI-generated stills (maybe none; AI stills already look enough like stock photography that adding wobble feels weird)

**First-source validation gate:** ask the user if they actually want this pipeline before investing further.
