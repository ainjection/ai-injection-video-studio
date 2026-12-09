"""Exact safe-zone audit of a HyperFrames short: opens index.html in headless Chromium, seeks the timeline every
0.25 s, and reports every VISIBLE text element whose box enters the app-UI zones (top 200 px, bottom fifth
y > 1536, right buttons x > 930 for 900 < y < 1536). Art is ignored; only real text nodes count.
python safezone_audit.py <project folder>   -> prints violations, exit code 1 if any."""
import sys, os, json, pathlib
from playwright.sync_api import sync_playwright
proj = os.path.abspath(sys.argv[1]); url = 'file:///' + os.path.join(proj, 'index.html').replace('\\', '/')
IGNORE = sys.argv[2].split(',') if len(sys.argv) > 2 else []           # css selectors to skip (e.g. a deliberate top HUD)
JS = r"""([t, ignore]) => {
  window.__timelines.main.seek(t, false);
  const Z = [['top', 0, 0, 1080, 200], ['bottom fifth', 0, 1536, 1080, 1920], ['buttons', 930, 900, 1080, 1536]];
  const out = []; const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const vis = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const s = getComputedStyle(e);
      if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < .05) return false; } return true; };
  const seen = new Set();
  while (walker.nextNode()) { const n = walker.currentNode; if (!n.textContent.trim()) continue; const el = n.parentElement;
    if (seen.has(el) || !vis(el) || ignore.some(q => el.closest(q))) continue; seen.add(el);
    const r = document.createRange(); r.selectNodeContents(n); const b = r.getBoundingClientRect(); if (!b.width) continue;
    for (const [name, x0, y0, x1, y1] of Z) if (b.left < x1 && b.right > x0 && b.top < y1 && b.bottom > y0)
      out.push(`${name}: "${n.textContent.trim().slice(0, 40)}" box ${Math.round(b.left)},${Math.round(b.top)}-${Math.round(b.right)},${Math.round(b.bottom)}`); }
  return out; }"""
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(viewport={'width': 1080, 'height': 1920})
    pg.goto(url); pg.wait_for_timeout(4000)
    assert pg.evaluate('!!(window.__timelines && window.__timelines.main)'), 'no main timeline on the page'
    dur = pg.evaluate('window.__timelines.main.duration()'); hits = {}
    t = 0.0
    while t < dur:
        for h in pg.evaluate(JS, [t, IGNORE]):
            key = h.split(' box ')[0]; hits.setdefault(key, {'ts': [], 'box': h.split(' box ')[1]})['ts'].append(round(t, 2))
        t += .25
    br.close()
for h, v in hits.items(): print(f"{v['ts'][0]:6.2f}-{v['ts'][-1]:6.2f}s  {h}  (box {v['box']})")
print(f'{len(hits)} safe-zone violation(s) in {dur:.1f}s' if hits else f'clean: no visible text in the safe zones ({dur:.1f}s checked)')
sys.exit(1 if hits else 0)
