# Chalk slide-deck prompt template

Used in Phase 2 to generate the PDF deck via `notebooklm generate slide-deck`.

## Fill these placeholders before firing

| Placeholder | Source |
|---|---|
| `[TITLE]` | Lesson title (e.g. "From Basic Prompts to Agent-Driven Automation") |
| `[SLIDE_N_DESCRIPTION]` | One sentence describing what each slide covers + the 3D object floating on it |

## The prompt

```
Create a 10-slide presenter deck titled '[TITLE]' for AI Injection Skool members.
This is teaching material — each slide is ONE concept the student needs to grasp.

Design: Dark blackboard look on #0a0e1a background. Slab serif titles in #00d4ff
cyan. Body handwritten chalk-style in #f5f5f5 off-white. Each slide features one
glossy 3D object floating above the chalk background, with #ff00d4 magenta dashed
connector lines linking it to surrounding sketch labels. Every slide: dashed
#00d4ff border + lightning-bolt icon in top-right corner. PRIMARY #00d4ff cyan,
SECONDARY #ff00d4 magenta.

Slide 1: [SLIDE_1_DESCRIPTION]
Slide 2: [SLIDE_2_DESCRIPTION]
...
Slide 10: [SLIDE_10_DESCRIPTION]

CRITICAL: Every slide — slab serif TITLE in #00d4ff at top, dashed #00d4ff border,
lightning-bolt icon top-right. Chalk body text. #0a0e1a background. One 3D object
per slide. #00d4ff PRIMARY, #ff00d4 SECONDARY.
```

## Slide description format

Each `[SLIDE_N_DESCRIPTION]` should be ~120-160 characters. Specific 3D object + labels. Format:

```
Slide N: '<TITLE_CAPS>'. 3D <OBJECT> floating <POSITION>. Chalk labels: '<L1>,' '<L2>,' '<L3>.' Dashed magenta arrow pointing to <KEY_ELEMENT>.
```

## 3D object suggestions by topic

| Topic | 3D object |
|---|---|
| Data / knowledge | glowing books or filing cabinet |
| Actions / automation | terminal monitor / glowing robot |
| Time / scheduling | clock or calendar |
| Mobile / notifications | smartphone |
| AI / thinking | brain model |
| Cloud / remote | glowing cloud |
| Steps / process | numbered podium or staircase |
| Decision / choice | balance scale |
| Future / question | glowing question mark |
| Action plan / week | flip calendar |
| Trophy / win | shiny trophy |
| Safety / warning | warning sign / hazard cone |
| Connection / sharing | radar dish or signal tower |
| Reflection / coaching | mirror |
| Tools / build | toolbox |

## Submission command

```bash
python -m notebooklm generate slide-deck "<FILLED PROMPT>" \
  --format presenter --length default --notebook <id>
```

Returns artifact id. Poll with `notebooklm artifact list --notebook <id>`.

## Download

```bash
python -m notebooklm download slide-deck "<output_path>.pdf" \
  --notebook <id> --name "<title-fragment>"
```

## Proven

First demo: a "Mastering AI Agents" lesson. The chalk + 3D look was judged the winning aesthetic. Don't change it without explicit approval.
