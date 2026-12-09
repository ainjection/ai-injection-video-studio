---
model: haiku
name: prompt-lint
description: Pre-flight check any image or video generation prompt against documented, repeatable failures BEFORE spending credits — Seedance NSFW trigger words, Soul garbling text, missing sound:off on Kling, AI exteriors on real property listings, banned Veo Quality. Run this on every prompt before calling Higgsfield, Flow, Seedance, Soul or Kling.
---

# Prompt pre-flight lint

Every rule here comes from a generation failure that was already paid for and written down. Running it costs nothing and takes a second; skipping it costs credits and a re-render.

## Run it

The linter is a small Python script plus a rules file, bundled in `scripts/` (`<lint-dir>` below = this skill's `scripts` folder). Edit `rules.json` to add your own failures.

```bash
python <lint-dir>/lint.py "<the prompt>" --model seedance
python <lint-dir>/lint.py --file prompt.txt --model soul --persona <persona>
python <lint-dir>/lint.py "<prompt>" --json      # machine-readable
```

`--model` (seedance | soul | kling | flow), `--persona` (any persona you have rules for), `--domain` (realestate) are all optional — with none given it infers which rule sets apply from the prompt text. Passing them explicitly is more reliable.

**Exit code is the contract:** `0` = clean or warnings only, `1` = blocked, `2` = nothing to lint. That exit code is what makes this loopable — a fix-and-recheck loop stops when it returns 0, which is a real finish line, not "until it looks better".

## Using it in a loop

Cap the retries. Rewrite the prompt to clear the violation, re-lint, and stop at 0 — or after 5 passes, showing the violation rather than spinning.

```
draft prompt → lint → blocked? → rewrite addressing the named rule → lint again
             → clean (exit 0) → generate
             → still blocked after 5 → stop and show the user the violation
```

Never silently drop a prompt. Every finding prints what matched, why the rule exists, how to fix it, and where the rule came from.

## Rules live in one file

`<lint-dir>/rules.json` — grouped into `global`, `models`, `personas`, `domains`. Each rule has an `id`, a regex `pattern`, a `severity` (`block` / `warn` / `require`), a `why`, a `fix`, and a `source` (a note on the failure that produced it).

Severities: **block** = must not appear. **require** = must appear (e.g. `sound:off` for Kling). **warn** = surfaced but doesn't fail the check.

Starter rules worth having:
- Seedance: block "impact", "bleeds", "climax", "gritty", "tension" (these trip the NSFW filter).
- Soul: warn on any text, signage or lettering in the scene (Soul garbles text; use a model that renders text).
- Kling: require `sound:off` when the clip will get its own audio.
- Flow: block Veo 3.1 Quality (use Fast or Lite).
- Real estate: block AI-generated exteriors of a real listing (use real drone footage).

## Keeping it honest

- **Add a rule** whenever a generation fails for a repeatable, documented reason — and note where it came from.
- **Delete a rule** the moment it produces a false positive. A lint that cries wolf gets ignored, which is worse than no lint. The `source` field exists so you can trace where a bad rule came from.
- Keep it to roughly a page per model. This is a list of known landmines, not a style guide.
