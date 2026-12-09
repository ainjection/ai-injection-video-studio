# Style recipe · talking-head-broll (STUB — needs first-source validation)

For sources where a person is on camera most of the time with B-roll cutaways. Common on YouTube education / business / how-to channels.

## Tells

- Recognisable host on camera for >50% of the video
- B-roll cuts (stock footage, screen recordings, illustrations) used to illustrate points
- Lower-third or kinetic captions, often platform-style (CapCut-default-y)
- Pacing typically 5-10s per cut

## Proposed recipe — NOT YET VALIDATED

This is a sketch. Validate the actual pacing + visual choices against the first real source we run through this pipe before locking.

### Master "host" decision

**Three options, pick at sign-off time:**
1. **AI clone of the user** — needs voice clone + face image, expensive setup, highest brand value once locked
2. **AI persona** — a separate AI character hosting on camera
3. **No talking head** — pure B-roll + kinetic typography (falls back to [kinetic-typography.md](kinetic-typography.md))

### Per-scene visual plan

- Open and close with host shot (~3s each)
- Middle = B-roll cuts every 4-6s
- B-roll generated via Higgsfield (photoreal or illustrated depending on tone) using one prompt per cut
- Captions: kinetic typography burned in, word-synced via Whisper

### Render settings

- Per-cut: same single-ffmpeg-invocation pattern as cartoon-explainer recipe
- Resolution: match source (usually 1920×1080)
- Caption font: Inter or Anton (corporate-bold), not Caveat (Caveat is too informal for this register)
- Caption animation: simpler — fade-in + slide-up, no rotation

### Open questions

- How many B-roll gens per scene? Probably 2-3 (every 6-8s) — far fewer than cartoon-explainer's 1 per 3s, because the host shot does some of the visual work.
- Voice clone vs edge-tts trade-off is the user's call.
- Whether to keep the original host's face for "establishing shots" (fair use vs IP risk).

**First-source validation gate:** run one real talking-head URL through Phase 1-4, produce a dry-run, get the user's reaction before generating any assets.
