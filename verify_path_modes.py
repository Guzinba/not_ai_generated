"""Check the supplied shared rules against fresh solutions for all CSV cases."""
import csv
import json
from pathlib import Path

from artifact_provenance import snapshot, verify
from benchmarks_v2.benchmark import evaluate, greedy, read_json
from team_solution import solve_case, strip_edge_ids


def main():
    with Path('team_vs_greedy.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    metadata = verify(rows)
    before = snapshot(metadata['cases_dir'])
    explicit_stops = auto_stops = empty_paths = 0
    for n, row in enumerate(rows, 1):
        case = read_json(Path(metadata['cases_dir']) / (row['case'] + '.json'))
        solution, _ = solve_case(case)
        stations = {s['id']: s['node_id'] for s in case['stations']}
        trucks = {t['id']: t['start_node_id'] for t in case['trucks']}
        for route in solution['routes']:
            current = trucks[route['truck_id']]
            for stop in route['stops']:
                if not isinstance(stop.get('edge_ids'), list):
                    raise ValueError(f"{case['id']}: missing explicit edge_ids")
                explicit_stops += 1
                target = stations[stop['station_id']]
                if current == target:
                    if stop['edge_ids'] != []:
                        raise ValueError(f"{case['id']}: stop at current node requires empty edge_ids")
                    empty_paths += 1
                current = target
        auto = strip_edge_ids(solution)
        for route in auto['routes']:
            for stop in route['stops']:
                if 'edge_ids' in stop:
                    raise ValueError(f"{case['id']}: edge_ids present in auto mode")
                auto_stops += 1
        for mode, candidate in [('team', solution), ('auto', auto), ('greedy', greedy(case))]:
            result = evaluate(case, candidate)
            if not result['complete'] or abs(result['makespan_minutes'] - float(row[mode+'_make'])) > 1e-9 or round(result['distance_km'], 2) != float(row[mode+'_km']):
                raise ValueError(f"{case['id']}: {mode} differs from the recorded complete run")
        if n % 100 == 0:
            print(f'{n}/1000 path-mode checks', flush=True)
    if before != snapshot(metadata['cases_dir']):
        raise ValueError('Inputs changed during path-mode audit')
    report = dict(ok=True, cases=len(rows), explicit_stops=explicit_stops, auto_stops=auto_stops,
                  empty_paths_checked=empty_paths,
                  missing_explicit_edge_ids=0, unexpected_auto_edge_ids=0,
                  csv_sha256=metadata['csv_sha256'], solver_sha256=before['team_solution.py'],
                  greedy_mode='Official greedy stop plan evaluated by the official router in both comparison tables',
                  scope='Known closures at input time; this audit does not certify online replanning')
    Path('docs/path_mode_check.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print('PASS: all 1000 fresh solutions comply with explicit/auto field rules and match CSV metrics')


if __name__ == '__main__':
    main()
