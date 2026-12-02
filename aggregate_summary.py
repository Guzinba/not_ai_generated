"""Per-difficulty aggregation of team_vs_greedy.csv (artifact of run_team.py)."""
import csv
from collections import defaultdict

rows = list(csv.DictReader(open('team_vs_greedy.csv', encoding='utf-8')))
agg = defaultdict(lambda: {'n': 0, 'tm': 0.0, 'tk': 0.0, 'gm': 0.0, 'gk': 0.0, 'wk': 0, 'wm': 0})
for r in rows:
    d = agg[r['difficulty']]
    tm, tk = float(r['team_make']), float(r['team_km'])
    gm, gk = float(r['greedy_make']), float(r['greedy_km'])
    d['n'] += 1
    d['tm'] += tm; d['tk'] += tk; d['gm'] += gm; d['gk'] += gk
    d['wk'] += tk < gk - 1e-9
    d['wm'] += tm < gm - 1e-9

for k in ('easy', 'medium', 'hard', 'edge'):
    d = agg[k]; n = d['n']
    print(f"{k}: n={n} | team make {d['tm']/n:.2f} km {d['tk']/n:.2f} | "
          f"greedy make {d['gm']/n:.2f} km {d['gk']/n:.2f} | "
          f"km wins {d['wk']}/{n}, make wins {d['wm']}/{n}")