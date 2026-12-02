"""Run eight portable demos through the supplied visualizer in headless Edge."""
import argparse
import hashlib
import html
import json
import os
from pathlib import Path
import re
import subprocess

from benchmarks_v2.benchmark import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare-only', action='store_true')
    parser.add_argument('--browser', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    payload = []
    for path in sorted((root / 'examples/final').glob('*.case.json')):
        case = json.loads(path.read_text(encoding='utf-8'))
        for suffix in ('.json', '.auto.json'):
            solution_path = path.with_name(case['id'] + suffix)
            solution = json.loads(solution_path.read_text(encoding='utf-8'))
            result = evaluate(case, solution)
            if not result['complete']:
                raise ValueError(f'Incomplete Python demo: {solution_path}')
            payload.append(dict(case=case, solution=solution, name=solution_path.name,
                                expected={k: result[k] for k in ('complete', 'makespan_minutes', 'distance_km', 'unmet_target', 'reroute_count')}))
    if len(payload) != 8:
        raise ValueError('Expected four cases and eight solutions')
    out = root / 'out'
    out.mkdir(exist_ok=True)
    source = (root / 'vizualizator.html').read_text(encoding='utf-8')
    script = (root / 'tools/visualizer_smoke.js').read_text(encoding='utf-8').replace('__DEV4_PAYLOAD__', json.dumps(payload))
    harness = out / 'visualizer_test.html'
    harness.write_text(source.replace('</body>', '<script>\n'+script+'\n</script></body>'), encoding='utf-8')
    if args.prepare_only:
        print(f'Prepared {harness}')
        return
    browser = args.browser or Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)')) / 'Microsoft/Edge/Application/msedge.exe'
    if not browser.is_file():
        raise SystemExit('Edge not found; specify --browser PATH to a Chromium-compatible browser')
    command = [str(browser), '--headless', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
               '--allow-file-access-from-files', '--user-data-dir='+str(out/'edge-dev4-profile'),
               '--virtual-time-budget=30000', '--window-size=1440,1100',
               '--screenshot='+str(out/'visualizer.png'), '--dump-dom', harness.as_uri()]
    process = subprocess.run(command, capture_output=True, check=True, timeout=90)
    (out/'edge_stderr.log').write_bytes(process.stderr)
    (out/'visualizer_dom.html').write_bytes(process.stdout)
    match = re.search(r'<pre id="dev4-test-result"[^>]*>(.*?)</pre>', process.stdout.decode('utf-8'), re.S)
    if not match:
        raise ValueError('Browser test did not finish')
    report = json.loads(html.unescape(match.group(1)))
    if not report['ok'] or len(report['results']) != 8:
        raise ValueError(report)
    report.update(browser='Microsoft Edge headless',
                  scope='Real file inputs, Start/Pause, animation clock and rendering; one auto distance differs by 0.01 km; Python is authoritative',
                  visualizer_sha256=hashlib.sha256((root/'vizualizator.html').read_bytes()).hexdigest(),
                  solver_sha256=hashlib.sha256((root/'team_solution.py').read_bytes()).hexdigest(),
                  csv_sha256=hashlib.sha256((root/'team_vs_greedy.csv').read_bytes()).hexdigest(),
                  demo_hashes={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'examples/final').glob('*.json')},
                  screenshot='out/visualizer.png (ignored local verification artifact)')
    (root/'docs/visualizer_check.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print('PASS: eight browser imports and animations. See docs/visualizer_check.json for metric differences.')


if __name__ == '__main__':
    main()
