"""Evaluate the current solver snapshot in both modes against greedy."""
import csv
import argparse
import sys
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from benchmarks_v2 import benchmark as B
from team_solution import solve_case, strip_edge_ids
from artifact_provenance import snapshot, sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='?', default='benchmarks_v2/cases')
    parser.add_argument('--frozen', action='store_true', help='Use only after team confirmation of a solver freeze')
    args = parser.parse_args()
    cases_dir = args.cases
    sources = snapshot(cases_dir)
    started = datetime.now(timezone.utc).isoformat()
    paths = sorted(Path(cases_dir).glob('*.json'))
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
    if sources != snapshot(cases_dir):
        raise RuntimeError('Inputs changed during benchmark; results discarded')
    with open('team_vs_greedy.csv', 'w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metadata = dict(started_utc=started, completed_utc=datetime.now(timezone.utc).isoformat(),
                    python=platform.python_version(), command=['python', 'run_team.py', *sys.argv[1:]],
                    cases_dir=cases_dir, sources=sources, csv_sha256=sha256('team_vs_greedy.csv'),
                    case_count=len(rows), frozen=args.frozen,
                    freeze_status=('Team-confirmed freeze (asserted with --frozen)' if args.frozen else 'Not confirmed by the team; snapshot verification run'))
    Path('docs').mkdir(exist_ok=True)
    Path('docs/run_metadata.json').write_text(json.dumps(metadata, indent=2)+'\n', encoding='utf-8')
    for mode in ('team', 'auto', 'greedy'):
        print(f"{mode}: {sum(r[f'{mode}_complete'] for r in rows)}/{len(rows)} complete; {sum(bool(r[f'{mode}_error']) for r in rows)} errors")
    if any(not r[f'{m}_complete'] or r[f'{m}_error'] for r in rows for m in ('team', 'auto', 'greedy')):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
