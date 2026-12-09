"""Cover / thumbnail for a short (never a raw frame grab): a chosen frame, darkened, with a 3-8 word title that sells the
outcome, everything inside the middle 3:4 (y 240-1680) so the profile grid crop keeps it.
python cover.py <video.mp4> <time_s> "<TITLE LINE 1>" ["<LINE 2>"] [--accent #f2c35c] [--font path/to/Fraunces.ttf]
-> <video>-cover.jpg. Default font: kit/fonts/Fraunces.ttf (download Fraunces from Google Fonts, OFL)."""
import sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

def opt(args, name, default):
    if name in args: i = args.index(name); v = args[i + 1]; del args[i:i + 2]; return v
    return default

args = sys.argv[1:]
acc = opt(args, '--accent', '#f2c35c')
F = opt(args, '--font', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'Fraunces.ttf'))
v, t, lines = args[0], float(args[1]), args[2:]
out = os.path.splitext(v)[0] + '-cover.jpg'; tmp = out + '.png'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', v, '-frames:v', '1', tmp], check=True)
im = Image.open(tmp).convert('RGB').resize((1080, 1920)); os.remove(tmp)
im = ImageEnhance.Brightness(im).enhance(.8)
d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 240, 1080, 700), fill=(10, 4, 16, 150))
y = 300
for k, ln in enumerate(lines):
    size = 150
    while True:
        f = ImageFont.truetype(F, size)
        try: f.set_variation_by_axes([144, 800, 0, 0])   # Fraunces variable axes (opsz, wght, SOFT, WONK); static fonts skip this
        except Exception: pass
        if d.textlength(ln, font=f) <= 960 or size < 60: break
        size -= 6
    w = d.textlength(ln, font=f); x = (1080 - w) / 2
    d.text((x + 5, y + 7), ln, font=f, fill=(0, 0, 0, 200)); d.text((x, y), ln, font=f, fill=acc if k else '#ffffff')
    y += size * 1.08
im.save(out, quality=92); print(out)
