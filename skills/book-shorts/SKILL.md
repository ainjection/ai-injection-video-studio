---
name: book-shorts
description: Make a faceless vertical book short (YouTube Shorts / TikTok / Reels / Pinterest) for any author or book brand with the bundled kit - a proven hook adapted (not invented), a locked cold-read script, voiceover, word-by-word captions, safe zones, kit graphics, frame QA and a safe-zone audit. Use for any "make a short/reel/video for <book>", "new release video", "promo short" request about a book.
---

# Book shorts

Kit: `kit/` next to this file (kit.js, kit.css, words.py, hooks.py, script_check.py, safezone_audit.py,
safezone_qa.py, cover.py, postlink.py, STYLE.md, GRAPHICS.md). Read STYLE.md and GRAPHICS.md before planning. If you
have the HyperFrames skill, load it for the composition contract.

One topic, one short, one ask. Nothing is posted until the user has watched it and said where.

## 1. Topic card (2 min)
Book, its store link, the ONE thing the short proves (e.g. "each puzzle faces a picture you colour"), the proof assets
the user already owns (real cover, print PDF pages, photos of the printed book), and the ask (book link, plus any
lead magnet the brand offers).

## 2. Hook: adapt a proven one, don't write it
- Find short-form outliers on the topic from the last 3 months (the vidIQ MCP's outlier search (paid) or by hand). A
  source qualifies at 3x or more its channel's usual views.
- Get the transcript for 2-3 qualifiers; take the first spoken sentence word for word.
- Swap only the slots (the thing, the number, the audience). Score:
  `python kit/hooks.py "<proven>" "<v1>" "<v2>" --ratio <breakout>` -> keep >= 70%.
- It must read cold (no "it/this" with nothing to point at), real numbers only. Record source link + views in the
  project's HOOK.md.

## 3. Script, then LOCK before any voice
Shape (~30 s, about 105 words): hook / the viewer's problem in plain words / "First... Then..." steps (real pages on
screen) / the twist or best part / list of 3 / ask line.
Keep the script in the project's `make_vo.py` as `LINES = [(start, "spoken line"), ...]` (start in beats, or seconds
with `--seconds`), or in a text file with one spoken line per row. `script_check.py` and `words.py` read it.
- `python kit/script_check.py --seconds 30` (word count, money as words, hype words, number list to source-check).
- Cold read by a FRESH agent (Agent tool, general-purpose, no project context). Brief: "Read this script as a stranger
  who has never heard of this author. Flag every line that is unclear on its own and offer a plainer one; check line 2
  names a real problem; every line ends on something a graphic can show; every number is in this list of sources:
  [...]; return the fixed script and what changed." Apply, show the user if the wording changed a lot, then mark it
  LOCKED. Never edit after.

## 4. Voice + words
Match the voice and spelling to the audience (US-facing books: an American voice and US words). Send the user a short
sample of the hook line first. Paid TTS (ElevenLabs and similar): confirm the voice and cost with the user before a
new voice or a long batch.
Render one audio file per line to `assets/audio/vo/NN.mp3` (00, 01, ...), mix with a music bed, then
`python kit/words.py` -> words.json (word timestamps, faster-whisper).

## 5. Dissect, then build
Split every line into moments with its verb; the verb picks the motion (GRAPHICS.md table). Hook: no cut until the first
sentence ends. Under 0.5 s = a step on the current graphic. Claims show the real page within 2 s.
Build with the kit: `GS.makeCaptions` (y 1330, hide ranges where a graphic already shows the words), `GS.solveGrid`,
`GS.pageReveal`, `GS.countUp`, `GS.pills`, `GS.flurry`, `GS.endCard`, `GS.flash`. Copy kit.js and kit.css into the
project's `assets/kit/` (renders only see the project folder). All readable text inside STYLE.md's safe area.

## 5a. Stills first, render second
Before any full render: snapshot 4 to 6 full-size stills (`npx hyperframes snapshot`: frame 0 with the hook, each main
graphic, the real-page proof moment, the end card), look at each one yourself, then show them to the user in order with
one line each. Render only after their yes; a requested change is fixed and re-shot as a still, not as a render. Any
correction that would apply to the next short too goes into STYLE.md or this file the same day.

## 6. QA (never skip)
1. `npx hyperframes check` (a deliberate overlap like a stamp on a solved grid is allowed; say so).
2. `python kit/safezone_audit.py <project>` must print "clean".
3. Render, then frames every ~2 s on a contact sheet + full-size crops of anything small
   (`python kit/safezone_qa.py <video>` makes sheets with the app-UI zones tinted); loudness -14 to -15 LUFS.
4. Fix, re-render, repeat until every frame earns its place.
5. Book-video rules (first attempts without them scored about 4/10 at jury):
   - Phone footage of the book is never the main picture: render the real cover and pages from the print PDF; a phone
     clip is a 1-2 s cropped, graded "real book in hand" proof shot.
   - Frame 0 is the finished thumbnail: the real cover with the hook text on it, never black, blank or fading in;
     voice starts at 0. Extract frame 0 and look at it before any upload.
   - One caption system, letter shadow or outline only, no box, never over printed text or cover badges.
   - Voice carries to the end: no span over 5 s without it. A visual change every 1-2 s.
   - Master at -14 LUFS, true peak -1.5; music 0.5+ ducked under the voice.
   - End card animated about 1.5 s with a spoken "tap the link in my bio", never a frozen card.
   - Play the book's concept (a real quiz, a clue reveal, grey-to-colour wipe), not a generic slideshow.
   - A format that works well: the real cover opens, four real spreads turn with one caption each, end card with the
     real cover. AI video tools are fine for opening mood scenes but must never redraw the cover or invent pages.
6. If you have the video-jury skill (in this repo): two rounds, pass mark 7 on every score. Below 7 it is not finished.

## 7. Cover + post text
`python kit/cover.py <video> <t> "<LINE 1>" "<LINE 2>"` (3-8 words selling the outcome, inside the middle 3:4).
Needs a title font: put `Fraunces.ttf` (Google Fonts, OFL) in `kit/fonts/` or pass `--font <path>`.
Link every post to the author's own book page with a tracking tag rather than straight to the store, so the site's
analytics credit the post: `python kit/postlink.py <book-page-url> <platform> <post-name>` -> `...?src=yt-sudoku-release`.
One tag per post per platform (yt, tt, x, pin, fb, ig, li). Pinterest: tagged link in the description; TikTok: caption
links aren't clickable, so the link lives in the bio and the video says "link in bio". Max 5 hashtags.
Always set a cover image when posting (frame 0 or the cover.py output) so the profile grid never shows a flat square.
Send the user the post copy + cover; post only where they say.

## 8. TikTok: native upload
Only after the user has approved the video and said to post it.
1. The browser upload can cap the file size: re-encode to fit (e.g. about 9.3 MB for a 10 MB cap) as `<name>-up.mp4`,
   CBR, video bitrate = 9.3*8*1024/duration - 128 kbps, aac 128k, `-movflags +faststart -pix_fmt yuv420p`.
2. tiktok.com/tiktokstudio/upload in the browser, file on the "Select videos" input.
3. Caption: hook line (open with the search phrase), what's inside, "Link in bio.", then 5-6 niche hashtags, each
   typed and the top suggestion clicked so it links. No #fyp.
4. Edit cover > Upload cover: the frame with the hook text.
5. Show more: Comment and Reuse ON. Set the disclosure toggles to match the content and the platform's current rules;
   TikTok may add its own automatic AI label to AI imagery, so warn the user before posting.
6. Space posts with Schedule; a post shows "Content under review", then goes public in minutes.
