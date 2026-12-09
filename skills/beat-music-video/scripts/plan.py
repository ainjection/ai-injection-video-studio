"""Beat grid -> cut list for a music video. Cuts land on downbeats; lengths add up exactly; clips are never re-timed.
python plan.py beats.json sections.json clips_dir > cuts.json
sections.json: [{"t": 0.0, "clips": [1], "bars": 2}, {"t": 24.9, "clips": [4, 6], "bars": 1}, ..., {"t": 51.3, "end": true}]
  t     = where the section starts (lyric time is fine, it snaps to the nearest downbeat)
  clips = clip numbers to rotate through (clips_dir/clip-N.mp4)
  bars  = cut length in bars (2 for verses, 1 for high-energy choruses)
Each cut takes the next unused stretch of its clip (skipping the first 0.4 s of Omni settle), wrapping when a clip runs out."""
import json, subprocess, sys

beats = json.load(open(sys.argv[1]))
secs = json.load(open(sys.argv[2]))
cdir = sys.argv[3]
down = [b['t'] for b in beats['beats'] if b['bar_pos'] == 0]
bar = beats['period'] * 4 if 'period' in beats else 240 / beats['bpm']
snap = lambda t: min(down, key=lambda d: abs(d - t)) if t > 0.5 else 0.0

def dur(n):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                 f'{cdir}/clip-{n}.mp4'], capture_output=True, text=True).stdout)

used, cuts = {}, []
end = secs[-1]['t']
for s, nxt in zip(secs, secs[1:]):
    t, stop = snap(s['t']), (end if nxt.get('end') else snap(nxt['t']))
    k = 0
    while t < stop - 0.05:
        t1 = min(stop, t + s['bars'] * bar)
        if stop - t1 < bar * 0.5: t1 = stop          # never leave a sliver shorter than half a bar
        n = s['clips'][k % len(s['clips'])]; k += 1
        L = t1 - t; D = dur(n); m = used.get(n, 0.4)
        if m + L > D - 0.1: m = 0.4                   # clip exhausted: wrap
        cuts.append({'t0': round(t, 3), 't1': round(t1, 3), 'clip': n, 'media_start': round(m, 3)})
        used[n] = m + L; t = t1
total = sum(c['t1'] - c['t0'] for c in cuts)
assert abs(total - end) < 0.01, f'cuts add up to {total}, not {end}'
print(json.dumps(cuts, indent=1))
