"""Word-level timestamps for a short's voiceover, for 1-2 word captions snapped to the spoken word.
Usage (from a project folder that has make_vo.py with LINES = [(start_beat, text), ...] and assets/audio/vo/NN.mp3):
    python <path-to>/book-shorts/kit/words.py [--bpm 128] [--atempo 1.05] [--seconds]
Writes words.json: [{"w": "Solve", "s": 0.21, "e": 0.52}, ...] in composition seconds.
The mix trims leading silence and speeds each line by --atempo, so the same is applied here."""
import sys, json, argparse, subprocess, tempfile, os, importlib.util
ap = argparse.ArgumentParser(); ap.add_argument('--bpm', type=float, default=128); ap.add_argument('--atempo', type=float, default=1.05)
ap.add_argument('--model', default='small.en'); ap.add_argument('--seconds', action='store_true', help='LINES starts are seconds, not beats')
a = ap.parse_args()
spec = importlib.util.spec_from_file_location('vo', 'make_vo.py'); src = open('make_vo.py', encoding='utf-8').read()
LINES = eval(src[src.index('LINES = [') + 8:src.index(']\n', src.index('LINES = [')) + 1])
from faster_whisper import WhisperModel
m = WhisperModel(a.model, device='cpu', compute_type='int8')
out = []
for i, (start, text) in enumerate(LINES):
    t0 = start if a.seconds else start * 60 / a.bpm
    wav = os.path.join(tempfile.gettempdir(), f'gs_words_{i}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'assets/audio/vo/{i:02d}.mp3', '-af',
                    f'silenceremove=start_periods=1:start_threshold=-45dB,atempo={a.atempo}', '-ar', '16000', '-ac', '1', wav], check=True)
    segs, _ = m.transcribe(wav, word_timestamps=True, language='en', initial_prompt=text)
    ws = [w for sg in segs for w in sg.words]
    # keep the script's spelling (numbers, names) where the word counts line up
    script = text.replace('...', ' ').split()
    for k, w in enumerate(ws):
        word = script[k] if len(script) == len(ws) else w.word.strip()
        out.append(dict(w=word, s=round(t0 + w.start, 3), e=round(t0 + w.end, 3)))
json.dump(out, open('words.json', 'w'), indent=0)
print(len(out), 'words ->', 'words.json')
