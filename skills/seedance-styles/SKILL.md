---
name: seedance-styles
description: "Write Seedance 2.0 / Higgsfield video prompts that hold a style and a character across a whole clip. The structured prompt format (FORMAT / SUBJECT / @Image binding / LOGIC RULE / timecoded shot list), eight style presets, and the model-behaviour rules that were learned the expensive way. Triggers on \"seedance prompt\", \"video prompt\", \"/seedance-styles\", \"make a video in the style of\", \"why does the video keep\"."
---

# Seedance Styles

How to write a video prompt that comes back the way you asked. Built from prompts harvested off the Higgsfield public gallery plus every fault that has cost a real generation on a long-running character-led film series.

The single most important thing in this file: **never write what you do not want.** That is not a style preference, it is tested model behaviour, and it is at the bottom under THE NEGATION TRAP with the receipts.

---

## The structure

This is the shape strong authors on the Higgsfield gallery use. It beats prose because each block is a separate contract and the model can satisfy them one at a time.

```
FORMAT: 15s / 6 SHOTS / one line saying what actually happens

SUBJECT: @Image 1. Who or what it is, in one sentence.

<ATTRIBUTE> @Image 1: each physical fact tagged to the reference image
                      - face, body, wardrobe, paintwork, whatever matters

ENVIRONMENT: where, what time of day, what the weather is doing
MOOD: the emotional arc in one line - "brisk, turning quietly wistful"
MUSIC: what the audio bed does and where it lifts or dips
COLOR LOGIC: which colours dominate and which single colour is the accent
STYLE: the render look (see presets below)

LOGIC RULE: @Image 2 is the storyboard - its panels are the shots below, in
            that order, and panel 1 is the exact starting frame at 0:00.
            Only ONE <subject> is visible in frame at any time.
            <any physical constraint that has broken before>

---

SHOT 1 - 0:00 to 0:03. Camera position, lens, move. What happens.
SHOT 2 - 0:03 to 0:06. ...
```

### Why each part earns its place

**`@Image 1` tagged per attribute.** One blanket "match the reference sheet" at the top is weaker than tagging the reference against each individual fact. Bind it to the face, then again to the body, then again to the wardrobe.

**`@Image 2 ... panel 1 is the exact starting frame at 0:00`.** This is what finally made a storyboard's first panel become the literal first frame of the clip. Before this line, the model treated the board as a mood reference and invented its own opening.

**Timecoded shot list.** "Spend the time like this, open on X then go to Y" gives soft, drifting pacing. `SHOT 3 - 0:06 to 0:08` gives you the cut where you asked for it.

**`Only ONE <subject> visible at any time`.** Stops the model cloning your character into the background. Same family of rule as "only ever two wheels showing down a side".

---

## Style presets

Drop one of these into the STYLE block. They are written positively — they describe the look rather than banning the looks you do not want.

**Soft painterly 3D storybook** — children's books, gentle stories.
`Soft painterly 3D children's storybook render, warm cinematic light, gentle depth of field, rounded three-dimensional characters, rich and inviting.`

**Clean daylight realism** — lifestyle, influencer, product-in-use.
`Ultra-realistic, clean daylight cinematography, natural skin texture with visible pores, shallow-to-medium depth of field, no grain.`

**Anamorphic night cinema** — neon, rain, moody drama.
`Cinematic anamorphic look, teal and magenta grade, wet reflective surfaces, deep shadow, atmospheric haze, shallow focus with horizontal flares.`

**Commercial gloss** — ads, hero products, food.
`Premium commercial cinematography, high-key studio light, glossy specular highlights, macro detail, immaculate surfaces, saturated and appetising.`

**Documentary handheld** — reportage, authenticity.
`Handheld documentary camera, available light only, slight motion in the frame, natural unflattering exposure, 35mm, caught rather than staged.`

**Kinetic action** — chases, sport, energy.
`Aggressive speed ramping, whip transitions, motion blur, low-angle tracking, FPV pursuit, flying debris, dynamic racing shadows.`

**Golden hour warmth** — nostalgia, endings, romance.
`Low golden sun, long shadows, warm haze, lens bloom on the highlights, soft falloff into amber shadow.`

**Stylised CGI animation** — cartoon-adjacent without going flat.
`Rendered CGI animation still, subsurface-scattering skin, smooth simplified surfaces, exaggerated proportions, glossy toy-like finish, clean pastel background.`

---

## THE NEGATION TRAP

**Naming a fault summons it.** Every time. This has now been proven on both images and video, in both mid-prompt text and in a dedicated negative field.

| What was written | What came back |
|---|---|
| "NO PHONE, NO SCREEN, no user interface" | a bigger, more detailed phone UI |
| "THIS IS NOT A MAGAZINE COVER, no masthead, no barcode" | a full VOGUE cover with a barcode |
| "HER CAB IS COMPLETELY EMPTY, no hand ever touches her steering wheel" | a man sitting there with both hands on the wheel |
| "NEGATIVE PROMPT: visible cab interior, lettering on signs" | a visible cab interior, and a number plate |

**A separate NEGATIVE PROMPT block does not help.** It was tested as a controlled experiment — identical positive rules, one added negative line — and two of the six banned items came straight back. The label does not matter; the words still enter the prompt.

### The fix: describe a world where the thing cannot exist

| Instead of banning | Describe |
|---|---|
| "no phone in shot" | "her hands rest empty in her lap, an empty room otherwise" |
| "not a magazine cover" | "standing against a smooth charcoal wall, a single photograph filling the frame" |
| "nobody at the steering wheel" | "the front glass is one continuous almost-black tinted surface, mirroring the street" |
| "no number plate" | "the rear panel is smooth unbroken bodywork with only the two tail lights on it" |
| "her mouth never opens, no teeth" | "her mouth is one thin closed curve, and the only thing it does is bend at the ends" |

**Where negation still works:** blank signage on background architecture — "every sign, shop front and board stays completely blank" holds up reliably. The trap is specifically about UI chrome, framing devices, and anatomy the model wants to complete.

---

## Other tested model behaviour

**One instruction, one surface.** "Her windscreen AND her cab side windows are tinted" tinted the windscreen and left the side glass clear. Write compound surfaces as a single thing: "every pane of glass at the front of her is one continuous tinted surface."

**A missing subject loses the style.** In a scene where the referenced character does not appear, the reference image stops anchoring anything and the render drifts to flat 2D. Fix: "Image 1 is the reference sheet. Copy its exact rendering style for everything here — the same rounded three-dimensional way people and buildings are built. <Character> does not appear in this scene, but their world does."

**Safety refusals come from ordinary words.** On a gendered character, `tight`, `squeeze` and `flank` returned a flat `status: nsfw` on a children's storyboard. Use `close on`, `just about room`, `side`. Also strip `impact`, `bleeds`, `climax`, `tension` from cinematic prompts.

**The model draws the nouns you name.** `grille` bolts a radiator grille onto a face. `London double-decker` summons a Routemaster. Never name a thing as a comparison unless you want it drawn.

**Departures must show the back.** A front-facing subject shrinking into the distance reads as reversing. Write "we see the back of it, and it gets smaller as it goes."

**Abstract geography does not survive.** "UK left-hand traffic" gets staged continentally. Write the concrete geometry: which side it drives on, which side the door is on, which pavement people stand on.

**Design the shortest move between shots.** Ask what the engine has to invent to get from this shot to the next. If two people are on opposite sides of a road and the next shot has them together, the model will invent a U-turn or cheat a cut. Stage them on the same side so the move is a few yards.

---

## Reference images

- Two images is the working pattern: **Image 1 = the character/style sheet, Image 2 = the storyboard.**
- Say what each one IS in the first paragraph, then tag `@Image 1` against every physical attribute.
- Multi-character scenes need **every** character's sheet attached, or the model clones the protagonist into the other roles.
- Sample a **hex code** off the reference and state it. A number is precise in a way prose is not — on one character series it pulled colour accuracy from 33 off the sheet to 25.6.

---

## Settings and cost (Higgsfield, checked 2026-08-03)

| | |
|---|---|
| Model id | `seedance_2_0` (also `seedance_2_0_mini`, 480p/720p only) |
| Resolutions | 480p / 720p / 1080p / 4k — **4k and 1080p need `mode: "std"`** |
| Duration | 4–15s via MCP |
| Media roles | start_image, end_image, image_references, video_references, audio_references |
| 4K, 5s | 110 credits |
| 4K, 15s | 330 credits |
| 1080p, 15s | 135 credits |

Roughly 22 credits per second at 4K. Unless the deliverable is genuinely watched at 4K, 1080p is the sane choice — most films assemble at 1080p and throw the extra resolution away.

---

## Harvesting more prompts

The Higgsfield gallery exposes every public generation's full prompt, its MP4, and its reference images. `reference/gallery-extractor.js` is the snippet — open a gallery preview (`?preview=<id>`), run it through `browser_evaluate`, and it returns prompt, video URL and reference image URLs. Both download with plain curl.

Reading public prompts to learn structure is what the gallery's Copy button is for. Other people's finished clips are not yours to republish.
