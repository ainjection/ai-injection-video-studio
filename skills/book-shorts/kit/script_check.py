"""Mechanical checks on a short's script before any voice is made (the cold read by a fresh agent covers meaning).
Reads LINES from ./make_vo.py (or a text file, one spoken line per row).
python script_check.py [script.txt] [--seconds 30]  -> prints problems; exit 1 if any.
Checks: total words for the length (about 3.5 spoken words a second for a typical narration voice, +/-15%), money or decimals written as
digits in the VOICE text (write them as words; captions keep numerals), hype words with no number beside them,
line 1 leaning on 'it/this/that' with nothing to point at, and every number listed so its source can be ticked."""
import re, sys
secs = float(sys.argv[sys.argv.index('--seconds') + 1]) if '--seconds' in sys.argv else 30
files = [a for a in sys.argv[1:] if not a.startswith('--') and not re.match(r'^[\d.]+$', a)]
if files:
    lines = [l.strip() for l in open(files[0], encoding='utf-8') if l.strip()]
else:
    src = open('make_vo.py', encoding='utf-8').read(); i = src.index('LINES = [')
    lines = [t for _, t in eval(src[i + 8:src.index(']\n', i) + 1])]
HYPE = {'amazing', 'incredible', 'insane', 'crazy', 'ultimate', 'best', 'perfect', 'revolutionary', 'mind-blowing', 'game-changer', 'unbelievable', 'huge'}
probs, nums = [], []
total = sum(len(l.split()) for l in lines); target = secs * 3.5
if not (target * .85 <= total <= target * 1.15): probs.append(f'{total} words for {secs:.0f}s; aim for about {target:.0f} ({target * .85:.0f}-{target * 1.15:.0f}).')
first = lines[0].lower().split()
if first and first[0] in ('it', 'this', 'that', 'these', 'they'): probs.append(f'Line 1 starts with "{first[0]}": a cold viewer has nothing for it to point at.')
for k, l in enumerate(lines, 1):
    for m in re.findall(r'[$£€]\s?\d[\d,.]*|\d+\.\d+', l): probs.append(f'Line {k}: "{m}" is digits in the voice text; write it as words ("five dollars and seventy cents").')
    ws = [w.strip('.,!?"').lower() for w in l.split()]
    for w in ws:
        if w in HYPE and not re.search(r'\d|one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand', l.lower()):
            probs.append(f'Line {k}: hype word "{w}" with no number beside it.')
    nums += [(k, n) for n in re.findall(r'\b\d[\d,]*\b|\b(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million)(?:[\s-]+(?:and\s+)?(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million))*)\b', l.lower())]
print('\n'.join('PROBLEM: ' + p for p in probs) or 'mechanical checks: clean')
print(f'{total} words, {len(lines)} lines. Numbers to source-check:', '; '.join(f'L{k} "{n.strip()}"' for k, n in nums) or 'none')
sys.exit(1 if probs else 0)
