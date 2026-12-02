"""Evaluate frozen solver in both modes against greedy."""
import csv
import sys
from pathlib import Path
from benchmarks_v2 import benchmark as B
from team_solution import solve_case, strip_edge_ids


def main():
    paths = sorted(Path(sys.argv[1] if len(sys.argv) > 1 else 'benchmarks_v2/cases').glob('*.json'))
    if not paths:
        raise SystemExit('No cases found; regenerate corpus first')
    rows = []
    for n, path in enumerate(paths, 1):
        case = B.read_json(path)
        row = {'case': case['id'], 'difficulty': case['difficulty']}
        try:
            sol, _ = solve_case(case)
            solve_error = ''
        except Exception as error:
            sol, solve_error = None, str(error)
        for mode in ('team', 'auto', 'greedy'):
            try:
                if mode != 'greedy' and sol is None:
                    raise ValueError(solve_error)
                candidate = B.greedy(case) if mode == 'greedy' else (sol if mode == 'team' else strip_edge_ids(sol))
                result = B.evaluate(case, candidate)
                row.update({f'{mode}_complete': result['complete'], f'{mode}_make': result['makespan_minutes'], f'{mode}_km': round(result['distance_km'], 2), f'{mode}_error': ''})
            except Exception as error:
                row.update({f'{mode}_complete': False, f'{mode}_make': None, f'{mode}_km': None, f'{mode}_error': str(error)})
        rows.append(row)
        if n % 100 == 0:
            print(f'{n}/{len(paths)} done', flush=True)
    with open('team_vs_greedy.csv', 'w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for mode in ('team', 'auto', 'greedy'):
        print(f"{mode}: {sum(r[f'{mode}_complete'] for r in rows)}/{len(rows)} complete; {sum(bool(r[f'{mode}_error']) for r in rows)} errors")
    if any(not r[f'{m}_complete'] or r[f'{m}_error'] for r in rows for m in ('team', 'auto', 'greedy')):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
