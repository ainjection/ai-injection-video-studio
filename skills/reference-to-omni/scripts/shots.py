"""Reference video -> Flow agent start+end shot list, one job per shot, keyframes = screenshots of the reference.
python shots.py plan.json
plan.json: {"ref": "<project>/ref/original.mp4", "out": "<project>", "crop": "crop=1680:945:120:135,scale=1920:1080" (or ""),
            "aspect": "16:9", "style": "Photorealistic live-action, cinematic, handheld camera. ",
            "shots": [{"t0": 0.0, "t1": 5.0, "motion": "she walks in ... kicks"}, ...]}
Writes <out>/keys/K<n>-<t>.jpg, <out>/keys-sheet.jpg (look at it: no blur, no text), <out>/jobs/shot-<n>.json.
Each job holds the prompt, the start and end image paths and the settings: paste them into the Flow UI by hand
(attach start image, then end image, paste prompt), or feed them to your own Flow automation. One shot at a time."""
import json, os, subprocess, sys

p = json.load(open(sys.argv[1], encoding='utf-8'))
out, ref = p['out'], p['ref']
os.makedirs(f'{out}/keys', exist_ok=True); os.makedirs(f'{out}/jobs', exist_ok=True)
times = sorted({round(t, 2) for s in p['shots'] for t in (s['t0'], s['t1'])})
key = {}
for i, t in enumerate(times):
    f = f'{out}/keys/K{i + 1}-{t:05.2f}s.jpg'
    vf = ['-vf', p['crop']] if p.get('crop') else []
    # last frame of the file needs -sseof; a seek past the end returns nothing
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', ref, '-frames:v', '1', *vf, '-q:v', '2', f], check=True)
    assert os.path.getsize(f) > 10_000, f'empty frame at {t}s - use a slightly earlier time'
    key[t] = f
ins = sum([['-i', key[t]] for t in times], [])
n = len(times)
lay = '|'.join(f'{(i % 4) * 480}_{(i // 4) * 270}' for i in range(n))
flt = ''.join(f'[{i}]scale=480:270[s{i}];' for i in range(n)) + ''.join(f'[s{i}]' for i in range(n)) + f'xstack=inputs={n}:layout={lay}'
if n > 1:
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', flt, f'{out}/keys-sheet.jpg'], check=True)
proj = os.path.basename(out.rstrip('/\\'))
for i, s in enumerate(p['shots'], 1):
    secs = round(s['t1'] - s['t0'])
    prompt = (f"use image 1 as start frame and image 2 as end frame. {s['motion']} One continuous take, no cuts. "
              f"{p.get('style', '')}About {secs} seconds, one clip only. No music.")
    job = {'project': f'{proj}-shot-{i}', 'mode': 'agent', 'seconds': secs,
           'settings': {'mode': 'video', 'aspect': p.get('aspect', '16:9'), 'count': 1, 'resolution': '720p'},
           'prompt': prompt, 'start_image': key[round(s['t0'], 2)], 'end_image': key[round(s['t1'], 2)]}
    json.dump(job, open(f'{out}/jobs/shot-{i}.json', 'w', encoding='utf-8'), indent=1)
print(f'{n} keyframes, {len(p["shots"])} jobs -> {out}/jobs')
