"""Safe-zone QA for a rendered 1080x1920 short: frames every 0.5 s with the app-UI zones tinted red, on contact sheets,
plus an automatic flag list: frames where text-like detail (sharp light/dark edges) sits inside a zone.
python safezone_qa.py video.mp4 [out_folder]   -> out_folder/safe_sheet_N.jpg + safe_report.txt"""
import sys, os, subprocess, tempfile, glob
import numpy as np
from PIL import Image, ImageDraw
v = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(v), '..', 'qa')
os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-i', v, '-vf', 'fps=2', os.path.join(tmp, 'f%04d.png')], check=True)
fs = sorted(glob.glob(os.path.join(tmp, 'f*.png')))
ZONES = {'top': (0, 0, 1080, 200), 'bottom fifth': (0, 1536, 1080, 1920), 'buttons': (930, 900, 1080, 1536)}
flags, thumbs = [], []
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB'); a = np.asarray(im.convert('L')).astype(int)
    for name, (x0, y0, x1, y1) in ZONES.items():
        z = a[y0:y1, x0:x1]; edges = (np.abs(np.diff(z, axis=1)) > 90).mean()   # text = many sharp horizontal jumps
        if edges > 0.012: flags.append(f'{i / 2:5.1f}s  {name:13s} edge density {edges:.3f}')
    d = ImageDraw.Draw(im, 'RGBA')
    for (x0, y0, x1, y1) in ZONES.values(): d.rectangle((x0, y0, x1, y1), fill=(255, 0, 0, 70), outline=(255, 0, 0, 200), width=4)
    d.text((20, 210), f'{i / 2:.1f}s', fill=(255, 255, 0))
    thumbs.append(im.resize((216, 384)))
per = 24
for s in range(0, len(thumbs), per):
    ch = thumbs[s:s + per]; sheet = Image.new('RGB', (216 * 8, 384 * ((len(ch) + 7) // 8)), 'gray')
    for k, t in enumerate(ch): sheet.paste(t, ((k % 8) * 216, (k // 8) * 384))
    sheet.save(os.path.join(out, f'safe_sheet_{s // per + 1}.jpg'), quality=82)
open(os.path.join(out, 'safe_report.txt'), 'w').write('\n'.join(flags) or 'no text-like detail in the safe zones')
print(len(fs), 'frames;', len(flags), 'zone flags (see safe_report.txt; artwork can trip it, always look at the sheets)')
