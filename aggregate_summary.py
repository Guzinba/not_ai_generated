"""Generate both slide tables and docs/results.md from the final CSV."""
import csv
import hashlib
from pathlib import Path


def main():
    with Path('team_vs_greedy.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise SystemExit('Empty CSV')
    lines = ['# Final benchmark results', '', 'Frozen solver SHA256: `' + hashlib.sha256(Path('team_solution.py').read_bytes()).hexdigest() + '`.', 'Corpus: official manifest, 1000 cases. Distances rounded to 0.01 km per case before aggregation; wins use CSV values.', 'Averages include complete, error-free runs only; wins require both runs complete.', 'Greedy is a baseline heuristic, not an optimum. Its result is the same in both comparisons.', '']
    for mode, title in [('team', 'Explicit edge_ids'), ('auto', 'Auto routing (stop plan only)')]:
        lines += [f'## {title}', '', '| Difficulty | N | Complete | Make (min) | Km | Greedy make | Greedy km | Km wins | Make wins | Errors |', '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for difficulty in ('easy', 'medium', 'hard', 'edge', 'ALL'):
            sub = [r for r in rows if difficulty == 'ALL' or r['difficulty'] == difficulty]
            good = [r for r in sub if r[f'{mode}_complete'] == 'True' and not r[f'{mode}_error']]
            greedy = [r for r in sub if r['greedy_complete'] == 'True' and not r['greedy_error']]
            paired = [r for r in good if r in greedy]
            def avg(items, key):
                return f'{sum(float(r[key]) for r in items)/len(items):.2f}' if items else 'n/a'
            wins = [sum(float(r[f'{mode}_{metric}']) < float(r[f'greedy_{metric}']) - 1e-9 for r in paired) for metric in ('km', 'make')]
            errors = sum(bool(r[f'{mode}_error']) for r in sub)
            lines.append(f"| {difficulty} | {len(sub)} | {len(good)}/{len(sub)} | {avg(good, mode+'_make')} | {avg(good, mode+'_km')} | {avg(greedy, 'greedy_make')} | {avg(greedy, 'greedy_km')} | {wins[0]}/{len(paired)} | {wins[1]}/{len(paired)} | {errors} |")
        lines += ['']
    lines += ['## Validation scope', '', 'Successful official evaluation enforces deadlines, capacity, stock, path connectivity and road closures at entry. The CSV records errors for all three modes.', 'Closure violations mean entry into a closed road; the evaluator has no separate vehicle-collision metric.', '', 'Reproduce using README: How to reproduce the numbers in the slides.', '']
    report = '\n'.join(lines)
    Path('docs').mkdir(exist_ok=True)
    Path('docs/results.md').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()
