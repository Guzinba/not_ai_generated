"""Export Solution JSON for every case: submitted edge_ids + stop-plan-only variant."""
import json
import sys
from pathlib import Path

from team_solution import solve_case, strip_edge_ids


def main():
    cases = Path(sys.argv[1] if len(sys.argv) > 1 else "benchmarks_v2/cases")
    out = Path(sys.argv[2] if len(sys.argv) > 2 else "solutions")
    out.mkdir(parents=True, exist_ok=True)
    paths = sorted(cases.glob("*.json"))
    for n, p in enumerate(paths, 1):
        case = json.loads(p.read_text(encoding="utf-8"))
        sol, _ = solve_case(case)
        (out / f"{case['id']}.json").write_text(
            json.dumps(sol, ensure_ascii=False, indent=2), encoding="utf-8")
        (out / f"{case['id']}.auto.json").write_text(
            json.dumps(strip_edge_ids(sol), ensure_ascii=False, indent=2), encoding="utf-8")
        if n % 100 == 0:
            print(f"{n}/{len(paths)}", flush=True)
    print(f"exported {len(paths)} solutions to {out}/")


if __name__ == "__main__":
    main()