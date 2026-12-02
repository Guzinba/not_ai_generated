"""Refresh all DEV4 artifacts; stop immediately if any stage fails."""
import argparse
import subprocess
import sys
from pathlib import Path

DEMO_IDS = ('easy_daytime_s46', 'medium_morning_s11', 'hard_daytime_s100', 'edge_closure_detour')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--frozen', action='store_true', help='Use only after team confirmation')
    parser.add_argument('--browser-check', action='store_true', help='Also run the supplied visualizer in headless Edge')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    def run(*command):
        print('+ python ' + ' '.join(command), flush=True)
        subprocess.run([sys.executable, *command], cwd=root, check=True)
    protected = [root / 'benchmarks_v2/manifest.json', *sorted((root / 'benchmarks_v2/reference').glob('*.json'))]
    original = {p: p.read_bytes().replace(b'\r\n', b'\n') for p in protected}
    run('benchmarks_v2/generate.py')
    if any(p.read_bytes().replace(b'\r\n', b'\n') != data for p, data in original.items()):
        raise RuntimeError('Regeneration changed manifest/reference content; stop and investigate')
    run('-m', 'unittest', 'discover', '-s', 'benchmarks_v2', '-p', 'test_*.py')
    run('-m', 'unittest', 'test_artifact_provenance')
    run('run_team.py', 'benchmarks_v2/cases', *(['--frozen'] if args.frozen else []))
    run('verify_path_modes.py')
    run('export_solutions.py', 'benchmarks_v2/cases', 'examples/final', '--ids', *DEMO_IDS, '--include-cases')
    if args.browser_check:
        run('verify_visualizer.py')
    run('aggregate_summary.py')
    run('verify_dev4.py')
    print('DEV4 refresh complete. No Git commit or push was performed.', flush=True)


if __name__ == '__main__':
    main()
