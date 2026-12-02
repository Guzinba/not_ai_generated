"""Bind a benchmark run to its actual inputs and output bytes."""
import hashlib
import json
from pathlib import Path

SOURCES = ('team_solution.py', 'run_team.py', 'artifact_provenance.py',
           'benchmarks_v2/benchmark.py', 'benchmarks_v2/generate.py',
           'benchmarks_v2/manifest.json')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def snapshot(cases_dir):
    manifest = json.loads(Path('benchmarks_v2/manifest.json').read_text(encoding='utf-8'))
    paths = sorted(Path(cases_dir).glob('*.json'))
    expected = {entry['id']: entry for entry in manifest['cases']}
    if len(paths) != 1000 or {p.stem for p in paths} != set(expected):
        raise ValueError('Expected exactly the 1000 published cases')
    for path in paths:
        if sha256(path) != expected[path.stem]['sha256']:
            raise ValueError(f'Case SHA256 mismatch: {path}')
    return {name: sha256(name) for name in SOURCES}


def verify(rows):
    metadata = json.loads(Path('docs/run_metadata.json').read_text(encoding='utf-8'))
    if metadata['sources'] != snapshot(metadata['cases_dir']):
        raise ValueError('Benchmark inputs changed; rerun benchmark')
    if metadata['csv_sha256'] != sha256('team_vs_greedy.csv'):
        raise ValueError('CSV differs from recorded benchmark output')
    manifest = json.loads(Path('benchmarks_v2/manifest.json').read_text(encoding='utf-8'))
    expected = {e['id']: e['difficulty'] for e in manifest['cases']}
    if len(rows) != 1000 or {r['case'] for r in rows} != set(expected):
        raise ValueError('Missing or duplicate CSV cases')
    if any(r['difficulty'] != expected[r['case']] for r in rows):
        raise ValueError('Incorrect CSV difficulty')
    return metadata
