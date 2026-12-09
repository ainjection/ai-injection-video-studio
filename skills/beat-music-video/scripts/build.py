"""Beat music video -> HyperFrames project (9:16). Reads a folder holding:
  song.wav, beats.json (beats.py), words.json (lyrics [{w,s,e}]), cuts.json (plan.py), clips/clip-N.mp4,
  cover.jpg (end-card picture), fonts/Fraunces.ttf + fonts/Nunito.ttf (Google Fonts, OFL)
python build.py <src_dir> <project_dir> "<TITLE LINE 1>" "<TITLE LINE 2>" "<end line>" "<link line>" ["<badge>"] ["word1,word2"]
  badge     = short text on the round end-card badge (e.g. "NEW"); empty hides it
  last arg  = lyric words to highlight in the accent colour
Then: cd <project_dir> && npx hyperframes@latest check && npx hyperframes@latest render --fps 30 --quality high -o renders/out.mp4
Look: every cut on a downbeat; consecutive cuts from the same clip PUNCH (hard scale step 1.0 <-> 1.12, never a slow zoom);
every beat gives a small kick pulse; a flash only where the clip changes; lyrics pop word by word (book-shorts kit).
Set BOOK_SHORTS_KIT to the kit folder if book-shorts is not installed next to this skill."""
import json, os, shutil, subprocess, sys

src, proj = sys.argv[1], sys.argv[2]
t1, t2, endl, link, badge, hl = (sys.argv[3:9] + [''] * 6)[:6]
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.environ.get('BOOK_SHORTS_KIT') or os.path.join(HERE, '..', '..', 'book-shorts', 'kit')
FONTS = f'{src}/fonts'
cuts = json.load(open(f'{src}/cuts.json')); beats = json.load(open(f'{src}/beats.json')); words = json.load(open(f'{src}/words.json'))
END = round(cuts[-1]['t1'], 3)
for d in ('assets/clips', 'assets/kit', 'assets/fonts', 'assets/audio', 'renders'): os.makedirs(f'{proj}/{d}', exist_ok=True)
for f in ('kit.js', 'kit.css'): shutil.copy(f'{KIT}/{f}', f'{proj}/assets/kit/{f}')
for f in os.listdir(FONTS): shutil.copy(f'{FONTS}/{f}', f'{proj}/assets/fonts/{f}')
shutil.copy(f'{src}/song.wav', f'{proj}/assets/audio/song.wav')
if os.path.exists(f'{src}/cover.jpg'): shutil.copy(f'{src}/cover.jpg', f'{proj}/assets/cover.jpg')
for n in sorted({c['clip'] for c in cuts}):   # HyperFrames seeks: 1 s keyframes, no audio
    out = f'{proj}/assets/clips/clip-{n}.mp4'
    if not os.path.exists(out):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'{src}/clips/clip-{n}.mp4', '-an', '-c:v', 'libx264', '-crf', '18',
                        '-g', '30', '-keyint_min', '30', '-pix_fmt', 'yuv420p', out], check=True)
vids = '\n'.join(f'  <video id="c{i}" class="cut" src="assets/clips/clip-{c["clip"]}.mp4" muted playsinline data-start="{c["t0"]}" '
                 f'data-duration="{round(c["t1"] - c["t0"], 3)}" data-media-start="{c["media_start"]}" data-track-index="{i + 1}" data-volume="0"></video>'
                 for i, c in enumerate(cuts))
data = {'cuts': cuts, 'beats': [b['t'] for b in beats['beats']], 'words': words,
        'highlight': [w.strip().lower() for w in hl.split(',') if w.strip()]}
html = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
for k, v in {'%%END%%': str(END), '%%VIDEOS%%': vids, '%%DATA%%': json.dumps(data), '%%T1%%': t1, '%%T2%%': t2,
             '%%ENDL%%': endl, '%%LINK%%': link, '%%BADGE%%': badge, '%%BADGEDISPLAY%%': 'grid' if badge else 'none'}.items():
    html = html.replace(k, v)
open(f'{proj}/index.html', 'w', encoding='utf-8').write(html)
json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
           "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}},
          open(f'{proj}/hyperframes.json', 'w'), indent=2)
print(f'{proj}/index.html: {len(cuts)} cuts, {END}s')
