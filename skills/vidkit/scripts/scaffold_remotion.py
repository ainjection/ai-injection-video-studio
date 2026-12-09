#!/usr/bin/env python3
"""vidkit stage 5 - scaffold a fresh Remotion project from templates/remotion-base.
Usage: python scaffold_remotion.py <slug> [--no-install]
- copies templates/remotion-base -> $VIDKIT_ROOT/<slug>/remotion/
- generates src/Root.tsx with one <Composition> per segment (from segments.json)
- writes stub src/segments/Seg_NN.tsx so the project compiles before Claude codes them
- npm install (unless --no-install)
Coding the real segments = Claude's job (stage 6), following remotion-best-practices.
"""
import sys, os, json, shutil, subprocess
from pathlib import Path

ROOT = Path(os.environ.get("VIDKIT_ROOT", "vidkit-work"))  # set VIDKIT_ROOT to your work dir
SKILL = Path(__file__).resolve().parent.parent
BASE = SKILL / "templates" / "remotion-base"

STUB = '''import {{AbsoluteFill}} from "remotion";
import {{theme}} from "../theme";

// STUB - Claude replaces this in stage 6 from gemini-notes/seg_{nn:02d}.md + gt frames.
export const Seg_{nn:02d}: React.FC = () => {{
  return (
    <AbsoluteFill style={{{{backgroundColor: theme.bg, alignItems: "center", justifyContent: "center"}}}}>
      <div style={{{{color: theme.fg, fontFamily: theme.fontHeading, fontSize: 64}}}}>Seg {nn:02d}</div>
    </AbsoluteFill>
  );
}};
'''

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, shell=False)

def main():
    if len(sys.argv) < 2:
        print("usage: python scaffold_remotion.py <slug> [--no-install]"); sys.exit(1)
    slug = sys.argv[1]
    no_install = "--no-install" in sys.argv
    proj = ROOT / slug
    meta = json.loads((proj / "source.json").read_text())
    segs = json.loads((proj / "segments.json").read_text())
    rem = proj / "remotion"

    if rem.exists():
        print(f"[scaffold] {rem} exists - leaving it (delete to re-scaffold)")
    else:
        shutil.copytree(BASE, rem)
        print(f"[scaffold] copied base -> {rem}")

    w, h, fps = meta["width"], meta["height"], meta["fps"]
    segdir = rem / "src" / "segments"; segdir.mkdir(parents=True, exist_ok=True)

    imports, comps = [], []
    for seg in segs:
        n = seg["n"]
        frames = max(1, round(seg["duration"] * fps))
        stub = segdir / f"Seg_{n:02d}.tsx"
        if not stub.exists():
            stub.write_text(STUB.format(nn=n))
        imports.append(f'import {{Seg_{n:02d}}} from "./segments/Seg_{n:02d}";')
        comps.append(
            f'      <Composition id="Seg-{n:02d}" component={{Seg_{n:02d}}} '
            f'durationInFrames={{{frames}}} fps={{{fps}}} width={{{w}}} height={{{h}}} />'
        )

    root = (
        'import {Composition} from "remotion";\n'
        + "\n".join(imports)
        + "\n\nexport const RemotionRoot: React.FC = () => {\n  return (\n    <>\n"
        + "\n".join(comps)
        + "\n    </>\n  );\n};\n"
    )
    (rem / "src" / "Root.tsx").write_text(root)
    print(f"[scaffold] wrote Root.tsx with {len(segs)} compositions ({w}x{h} @ {fps}fps)")

    if not no_install:
        print("[scaffold] npm install (this can take a minute)...")
        r = run(["npm.cmd" if os.name == "nt" else "npm", "install"], cwd=str(rem))
        if r.returncode != 0:
            print("[scaffold] npm install FAILED:\n", r.stderr[-1500:]); sys.exit(1)
        print("[scaffold] npm install done")
    print(f"[scaffold] NEXT (stage 6): code each src/segments/Seg_NN.tsx from the notes + gt frames.")

if __name__ == "__main__":
    main()
