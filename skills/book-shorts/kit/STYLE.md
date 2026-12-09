# Book shorts: style sheet

The shorts sell books. The proof is the book itself: real pages, real puzzles, real pictures colouring in.
Four words for every frame: **simple, bold, big, clean**. A stranger reads any frame in about one second.

## Looks (pick one per short; one look per shelf so viewers learn it)
Example looks (swap in your brand's palette):
| Shelf | Ground | Accent | Title font | Body |
|---|---|---|---|---|
| Halloween / spooky | deep purple `#170a22`, purple radial `#4a2160` | gold `#f2c35c`, pumpkin `#ff7a1a` | Fraunces 800 | Nunito 800-900 |
| Christmas | forest `#10261c` | red `#d6453d`, gold | Fraunces 800 | Nunito |
| Kids learning | cream `#fff6e4` | teal `#1f8a8a`, coral `#e8483b`, sun `#ffc933` | Fredoka 700 | Nunito |
Dark/light rhythm: run the designed graphics in a dark run and a light (paper) run, flipping on a hard cut when the idea
changes (roughly 40-60% each). The hook and the ending stay in the home look. Never fade between tones, never flip every beat.

## Layout and safe zones (1080 x 1920) - enforced by `safezone_audit.py`
- **Top 0-200 px:** app header. No readable text (a thin mono HUD is allowed only if you pass it as an ignore selector on purpose).
- **Bottom fifth, y > 1536:** the app's caption and username. No readable text, ever. End-card CTAs sit above 1536.
- **Right edge, x > 930 for y 900-1536:** like / comment / share buttons. Keep text lines inside x 60-930 in the lower half.
- Captions live at **y = 1330** (the `GS.makeCaptions` default). Graphics own y 200-1300.
- Centre everything. A graphic hugging one side with empty space on the other looks unfinished.

## Captions
1-2 words at a time, snapped to the spoken word (`words.py` -> `words.json` -> `GS.makeCaptions`). Big (84 px Nunito 900),
white with a dark stroke, the key word in the accent colour. **Never on top of a graphic that already shows the same words**
(pass those ranges as `hide`).

## Motion and sound
- Hook: no cuts until the first spoken sentence ends. Something new lands about every second after that.
- Cut when the idea changes; while one idea runs, keep one graphic up and add to it (a row, a digit, a highlight).
- Numbers count up (`GS.countUp`), never just appear. Claims show proof within 2 seconds.
- No slow Ken Burns zoom. Pops, slides, wipes, whips.
- Every visual change gets a quiet sound: whoosh on a cut, tick on a build step. One music bed under the voice
  (music at 0.5 or more of the voice level, ducked); don't reuse the same bed as the previous post.
- If the brand has a lead magnet, plug it in every book short, and put the listing link in the post text.

## Never
- Text in the safe zones. A raw frame grab as the cover. Invented numbers. Hype words without a number.
- Money or decimals as digits in the voice script (write "nine ninety-nine"; captions keep "$9.99").
- A redrawn logo or a mock-up of a book page when the real page exists.
