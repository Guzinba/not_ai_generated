"""Export Solution JSON for every case: submitted edge_ids + stop-plan-only variant."""
import json
import argparse
import sys
from pathlib import Path

from team_solution import solve_case, strip_edge_ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cases', nargs='?', type=Path, default=Path('benchmarks_v2/cases'))
    parser.add_argument('out', nargs='?', type=Path, default=Path('solutions'))
    parser.add_argument('--ids', nargs='+', help='Export only these case IDs')
    parser.add_argument('--include-cases', action='store_true', help='Copy input cases for a portable demo')
    args = parser.parse_args()
    cases, out = args.cases, args.out
    out.mkdir(parents=True, exist_ok=True)
    paths = sorted(cases.glob("*.json"))
    if args.ids:
        missing = set(args.ids) - {p.stem for p in paths}
        if missing:
            parser.error(f'Unknown case IDs: {sorted(missing)}')
        paths = [p for p in paths if p.stem in args.ids]
    if not paths:
        parser.error('No cases found')
    for n, p in enumerate(paths, 1):
        case = json.loads(p.read_text(encoding="utf-8"))
        sol, _ = solve_case(case)
        from benchmarks_v2.benchmark import evaluate
        for candidate in (sol, strip_edge_ids(sol)):
            if not evaluate(case, candidate)['complete']:
                raise ValueError(f"Incomplete demo solution: {case['id']}")
        if args.include_cases:
            (out / f"{case['id']}.case.json").write_bytes(p.read_bytes())
        (out / f"{case['id']}.json").write_text(
            json.dumps(sol, ensure_ascii=False, indent=2), encoding="utf-8")
        (out / f"{case['id']}.auto.json").write_text(
            json.dumps(strip_edge_ids(sol), ensure_ascii=False, indent=2), encoding="utf-8")
        if n % 100 == 0:
            print(f"{n}/{len(paths)}", flush=True)
    print(f"exported {len(paths)} solutions to {out}/")


if __name__ == "__main__":
    main()
