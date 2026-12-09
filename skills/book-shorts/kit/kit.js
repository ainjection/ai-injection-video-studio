/* Book-shorts kit: shared pieces for faceless 1080x1920 book shorts (HyperFrames, seek-safe: every
   function is a pure function of t). Copy kit.js and kit.css into the project's assets/kit folder and
   load them from there after gsap. Guide: GRAPHICS.md, rules: STYLE.md. */
(function () {
  const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const seg = (t, a, b) => cl((t - a) / (b - a));
  const lerp = (a, b, u) => a + (b - a) * u;
  const eo = u => 1 - Math.pow(1 - u, 3);
  const eio = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
  const back = (u, s = 2) => 1 + (s + 1) * Math.pow(u - 1, 3) + s * Math.pow(u - 1, 2);

  /* SAFE ZONES (Instagram Reels / TikTok / YouTube Shorts UI, 1080x1920):
     top 0-200 = app header, bottom 1536-1920 = caption + username, x > 930 for y > 900 = like/comment/share.
     Anything a viewer must READ sits inside SAFE.box and left of SAFE.buttonsX in the lower half. */
  const SAFE = { top: 200, bottom: 1536, buttonsX: 930, buttonsY: 900, box: { x: 60, y: 200, w: 870, h: 1336 } };

  function pop(el, t, at, dur = .35, s = 2.2, base = '') {
    const u = cl((t - at) / dur); el.style.opacity = u > 0 ? 1 : 0; el.style.transform = `${base} scale(${back(u, s)})`; return u;
  }

  /* CAPTIONS: 1-2 words at a time, on the spoken word (words.json from words.py).
     Short words (<=3 letters) ride with the next word. Hidden inside `hide` ranges [[t0,t1],...]
     (use when a graphic already shows the same words). Sits at y = opts.y (default 1330, above the bottom fifth). */
  function makeCaptions(root, words, opts = {}) {
    const el = document.createElement('div'); el.className = 'gs-cap'; el.style.top = (opts.y || 1330) + 'px'; root.appendChild(el);
    const chunks = [];
    for (let i = 0; i < words.length; i++) {
      const w = words[i], nx = words[i + 1];
      const txt = w.w.replace(/\.\.\.$/, '');
      if (nx && txt.replace(/[^A-Za-z0-9]/g, '').length <= 3 && nx.s - w.e < .25 && !/[.,!?]$/.test(txt)) {
        chunks.push({ text: txt + ' ' + nx.w, s: w.s, e: nx.e }); i++;
      } else chunks.push({ text: txt, s: w.s, e: w.e });
    }
    chunks.forEach((c, k) => { const n = chunks[k + 1]; c.until = n && n.s - c.e < .6 ? n.s : c.e + .35; });
    const hide = opts.hide || [], hl = new Set((opts.highlight || []).map(s => s.toLowerCase()));
    return function (t) {
      const c = chunks.find(c => t >= c.s - .02 && t < c.until);
      if (!c || hide.some(([a, b]) => t >= a && t < b)) { el.style.opacity = 0; return; }
      if (el.dataset.k !== c.text) { el.dataset.k = c.text;
        el.innerHTML = c.text.split(' ').map(w => `<span class="${hl.has(w.replace(/[^A-Za-z0-9']/g, '').toLowerCase()) ? 'hl' : ''}">${w}</span>`).join(' '); }
      pop(el, t, c.s - .02, .12, 1.8, 'translateX(-50%)');
    };
  }

  /* PAGE REVEAL: a grey page (img) under an image-to-video clip of that page (video); the clip fades in at `at`. */
  function pageReveal(video, t, at, fade = .3) { video.style.opacity = seg(t, at, at + fade); }

  /* SOLVE GRID: digits of a real Sudoku write themselves in between t0 and t1.
     page: element holding the puzzle page image; grid: {x,y,w,h} as fractions of the page. Returns an animator. */
  function solveGrid(page, puzzle, solution, grid, t0, t1, color = '#ff7a1a') {
    const empt = puzzle.map((v, i) => v ? -1 : i).filter(i => i >= 0);
    const ds = empt.map((i, j) => {
      const d = document.createElement('i'); d.className = 'gs-digit'; d.textContent = solution[i]; d.style.color = color;
      const r = Math.floor(i / 9), c = i % 9;
      d.style.left = ((grid.x + (c + .5) * grid.w / 9) * 100) + '%'; d.style.top = ((grid.y + (r + .5) * grid.h / 9) * 100) + '%';
      page.appendChild(d); return { d, at: t0 + (t1 - t0) * j / empt.length };
    });
    return t => ds.forEach(o => { const k = cl((t - o.at) / .12); o.d.style.opacity = k; o.d.style.transform = `translate(-50%,-50%) scale(${1 + (1 - k) * .8})`; });
  }

  /* COUNT UP: numbers never just appear. */
  function countUp(el, t, t0, dur, target, fmt = n => Math.round(n).toLocaleString('en-US')) {
    el.textContent = fmt(target * eo(seg(t, t0, t0 + dur)));
  }

  /* PILLS: a row of stat pills landing one by one on their spoken words (ats = times). */
  function pills(els, t, ats) { els.forEach((e, i) => pop(e, t, ats[i], .3, 2.6)); }

  /* FLURRY: one picture at a time between t0 and t1, each pops in (no slow Ken Burns zoom). */
  function flurry(imgs, t, t0, t1) {
    const n = imgs.length, k = Math.min(n - 1, Math.floor((t - t0) / ((t1 - t0) / n)));
    imgs.forEach((im, i) => { const on = t >= t0 && t < t1 && i === k; im.style.opacity = on ? 1 : 0;
      if (on) { const u = cl((t - t0 - i * (t1 - t0) / n) / .18); im.style.transform = `rotate(${i % 2 ? 3 : -3}deg) scale(${lerp(1.15, 1, eo(u))})`; } });
  }

  /* END CARD (book): cover pops with a tilt, badge wobbles, lines rise, CTA pill pulses. els = {cover, badge, lines:[], pill, small} */
  function endCard(els, t, at) {
    const e = t - at; if (e < 0) return;
    els.cover.style.transform = `rotate(${lerp(-14, -3, eo(cl(e / .5)))}deg) scale(${back(cl(e / .45), 1.8)})`;
    if (els.badge) els.badge.style.transform = `rotate(${12 + Math.sin(e * 5) * 4}deg) scale(${back(cl((e - .35) / .35), 3)})`;
    (els.lines || []).forEach((l, i) => { const u = eo(cl((e - .5 - i * .15) / .3)); l.style.opacity = u; l.style.transform = `translateY(${(1 - u) * 50}px)`; });
    if (els.pill) { const u = cl((e - .9) / .35), p = 1 + .04 * Math.sin(t * 7) * (u >= 1); els.pill.style.opacity = u > 0 ? 1 : 0; els.pill.style.transform = `translateX(-50%) scale(${back(u, 2.6) * p})`; }
    if (els.small) els.small.style.opacity = seg(e, 1.5, 1.9);
  }

  /* FLASH on cuts: returns 0..1 for a list of cut times. */
  function flash(t, cuts, len = .14) { let f = 0; cuts.forEach(at => { const d = t - at; if (d >= 0 && d < len) f = Math.max(f, 1 - d / len); }); return f; }

  window.GS = { SAFE, cl, seg, lerp, eo, eio, back, pop, makeCaptions, pageReveal, solveGrid, countUp, pills, flurry, endCard, flash };
})();
