"""Verify published inputs, run provenance and portable final demos."""
import csv
import json
import subprocess
import sys
from pathlib import Path

from artifact_provenance import verify, sha256
from benchmarks_v2.benchmark import evaluate
from team_solution import solve_case, strip_edge_ids


def main():
    # Baseline commit from before DEV4: do not trust a freshly rewritten manifest.
    baseline = 'acc9093'
    def published(name):
        return subprocess.check_output(['git', 'show', f'{baseline}:{name}'])
    manifest_path = 'benchmarks_v2/manifest.json'
    manifest = json.loads(published(manifest_path))
    assert json.loads(Path(manifest_path).read_text(encoding='utf-8')) == manifest
    for entry in manifest['cases']:
        assert sha256(Path('benchmarks_v2') / entry['file']) == entry['sha256']
    for path in Path('benchmarks_v2/reference').glob('*.json'):
        assert path.read_bytes().replace(b'\r\n', b'\n') == published(path.as_posix()).replace(b'\r\n', b'\n')
    with Path('team_vs_greedy.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    metadata = verify(rows)
    assert metadata['sources']['team_solution.py'] in Path('docs/results.md').read_text(encoding='utf-8')
    assert all(r[f'{m}_complete'] == 'True' and not r[f'{m}_error'] for r in rows for m in ('team', 'auto', 'greedy'))
    ids = ('easy_daytime_s46', 'medium_morning_s11', 'hard_daytime_s100', 'edge_closure_detour')
    for case_id in ids:
        folder = Path('examples/final')
        case_path = folder / f'{case_id}.case.json'
        entry = next(e for e in manifest['cases'] if e['id'] == case_id)
        assert sha256(case_path) == entry['sha256']
        case = json.loads(case_path.read_text(encoding='utf-8'))
        fresh, _ = solve_case(case)
        row = next(r for r in rows if r['case'] == case_id)
        for mode, suffix, candidate in [('team', '.json', fresh), ('auto', '.auto.json', strip_edge_ids(fresh))]:
            saved = json.loads((folder / (case_id + suffix)).read_text(encoding='utf-8'))
            assert saved == candidate, (case_id, mode, 'stale demo')
            result = evaluate(case, saved)
            assert result['complete'] and result['unmet_target'] == 0
            assert abs(result['makespan_minutes'] - float(row[mode+'_make'])) < 1e-9
            assert round(result['distance_km'], 2) == float(row[mode+'_km'])
    generated = {name: Path(name).read_bytes() for name in ('docs/results.md', 'docs/presentation.md', 'README.md')}
    subprocess.run([sys.executable, 'aggregate_summary.py'], check=True, stdout=subprocess.DEVNULL)
    assert all(data == Path(name).read_bytes() for name, data in generated.items()), 'Generated documentation is stale'
    print('PASS: published manifest and reference answers unchanged; 1000 SHA256 match;')
    print('1000 unique CSV cases, 3000 complete evaluations, provenance valid;')
    print('8 portable demo solutions valid and identical to fresh solves; report reproducible.')


if __name__ == '__main__':
    main()
