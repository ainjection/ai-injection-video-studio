# Which graphic when (book-shorts kit)

Dissect the locked script first: split every line into moments (spoken start/end from `words.json`), write its job and
its verb. **The verb picks the motion.** Anything spoken in under ~0.5 s is a step on the graphic already on screen, never a new cut.

| The line is... | Show | Kit piece |
|---|---|---|
| The hook ("Solve a puzzle...") | the transformation itself, full frame, no cut until the sentence ends | full-frame clip + title (Fraunces, y 200-460) |
| A claim about the book ("every puzzle faces a picture") | the REAL spread from the book within 2 s | spread = two page images + `GS.solveGrid` / `GS.pageReveal` |
| "turns into / comes alive / colour it" | a grey page colouring in | `GS.pageReveal` over an image-to-video clip of THAT page |
| "solve / fill / complete" | the real puzzle solving digit by digit | `GS.solveGrid` (digits from the book's puzzle data) |
| A number ("100 puzzles") | the number, huge, counting up | `GS.countUp` |
| A list of 3 ("easy, medium, hard") | one pill per item, landing on its word | `GS.pills` with the word times |
| "all / every / one hundred" (one to many) | a fast flurry of real pages, one per beat | `GS.flurry` |
| A game or challenge ("can you find...") | countdown 3-2-1 on the spoken numbers, then the reveal | countdown + spotlight (build with `GS.pop` + `GS.flash`) |
| The ask / ending | cover pops, NEW RELEASE badge, CTA pill above y 1536 | `GS.endCard` |
| A lead magnet or bonus | its own card with the cover and a badge | `GS.endCard` with a different badge |

Composition patterns that work:
- spread solves + page reveals + flurry + end card (a puzzle book release)
- grey-to-colour montage, a wall of 9 pages, bonus card (a colouring book)
- a 3-round game, countdown on the spoken words, score HUD (a seek-and-find or quiz book)
- story clips in a vertical band with a blurred fill (a picture book)

Missing pieces (add to kit.js when a script needs them): before/after split, step ladder, map/route line.
