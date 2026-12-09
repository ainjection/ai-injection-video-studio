"""Score an adapted hook against the proven hook it was taken from (rule: adapt proven hooks, don't write them).
A source qualifies only at 3x+ its channel's usual views (e.g. a vidIQ outlier breakoutScore >= 3).
Kept share = longest run of the original's words kept IN ORDER / original word count. Aim >= 0.70.
python hooks.py "<proven hook>" "<my version 1>" ["<my version 2>" ...] [--ratio 5.2]
Also importable: kept_share(orig, mine)."""
import re, sys

def words(s): return re.findall(r"[a-z0-9']+", s.lower())

def kept_share(orig, mine):
    a, b = words(orig), words(mine)
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]          # longest common subsequence = words kept in order
    for i in range(len(a)):
        for j in range(len(b)):
            dp[i + 1][j + 1] = dp[i][j] + 1 if a[i] == b[j] else max(dp[i][j + 1], dp[i + 1][j])
    return dp[-1][-1] / max(1, len(a))

if __name__ == '__main__':
    av = sys.argv[1:]
    if '--ratio' in av: i = av.index('--ratio'); av = av[:i] + av[i + 2:]
    args = av
    if '--ratio' in sys.argv:
        r = float(sys.argv[sys.argv.index('--ratio') + 1])
        if r < 3: sys.exit(f'REJECT: source is only {r:.1f}x its channel average (need 3x+). Pick a different hook.')
    orig, mine = args[0], args[1:]
    for m in mine:
        k = kept_share(orig, m); print(f'{k:4.0%}  {"OK  " if k >= .7 else "LOW "} {m}')
