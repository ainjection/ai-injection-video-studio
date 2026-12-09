#!/usr/bin/env python3
"""Prompt pre-flight lint — catch documented generation failures before spending a credit.

Every rule comes from a real failed or wasted generation; each one carries a source
note so a stale rule can be traced and deleted.

    python lint.py "your prompt here" --model seedance
    python lint.py --file prompt.txt --model soul --persona example-persona
    python lint.py "..." --json          # machine-readable, for calling from a skill

Exit codes: 0 = clean (or warnings only), 1 = blocked. That exit code IS the
verifiable finish line — a loop retries until it returns 0, capped, never "until better".
"""
import argparse, json, os, re, sys

RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rules.json")
MAX_TEXT = 20_000


def collect_rules(cfg, prompt, model, persona, domain):
    """Gather the rules that apply: globals, plus any section whose match hits."""
    hay = f"{prompt} {model or ''} {persona or ''} {domain or ''}".lower()
    active = [("global", r) for r in cfg.get("global", [])]

    for section, explicit in (("models", model), ("personas", persona), ("domains", domain)):
        for key, block in cfg.get(section, {}).items():
            selected = (explicit or "").lower() == key
            # a section also activates if its match pattern appears in the prompt itself
            inferred = not explicit and re.search(block.get("match", key), hay, re.I)
            if selected or inferred:
                active += [(key, r) for r in block["rules"]]
    return active


def lint(prompt, cfg, model=None, persona=None, domain=None):
    findings = []
    for scope, rule in collect_rules(cfg, prompt, model, persona, domain):
        hits = [m.group(0) for m in re.finditer(rule["pattern"], prompt, re.I)]
        sev = rule["severity"]

        if sev == "require":
            if not hits:
                findings.append({**rule, "scope": scope, "matched": None,
                                 "message": "required but missing"})
        elif hits:
            findings.append({**rule, "scope": scope, "matched": sorted(set(hits)),
                             "message": "found " + ", ".join(f'"{h}"' for h in sorted(set(hits))[:4])})
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt", nargs="?", default="")
    ap.add_argument("--file")
    ap.add_argument("--model", help="seedance | soul | kling | flow")
    ap.add_argument("--persona", help="persona key in rules.json, e.g. example-persona")
    ap.add_argument("--domain", help="realestate")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    text = open(a.file, encoding="utf-8").read() if a.file else a.prompt
    if not text.strip():
        print("nothing to lint — pass a prompt or --file"); return 2
    text = text[:MAX_TEXT]

    cfg = json.load(open(RULES_PATH, encoding="utf-8"))
    findings = lint(text, cfg, a.model, a.persona, a.domain)
    blocks = [f for f in findings if f["severity"] in ("block", "require")]
    warns = [f for f in findings if f["severity"] == "warn"]

    if a.json:
        print(json.dumps({"clean": not blocks, "blocking": len(blocks),
                          "warnings": len(warns), "findings": findings}, indent=1))
        return 1 if blocks else 0

    if not findings:
        print("CLEAN — no rule violations."); return 0

    for f in findings:
        tag = {"block": "BLOCK", "require": "MISSING", "warn": "warn "}[f["severity"]]
        print(f"\n[{tag}] {f['id']}  ({f['scope']})")
        print(f"  {f['message']}")
        print(f"  why: {f['why']}")
        print(f"  fix: {f['fix']}")
        print(f"  source: {f['source']}")

    print(f"\n{len(blocks)} blocking, {len(warns)} warning(s).")
    return 1 if blocks else 0


if __name__ == "__main__":
    sys.exit(main())
