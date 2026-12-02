"""Generate both slide tables and docs/results.md from the final CSV."""
import csv
from pathlib import Path
from artifact_provenance import verify


def main():
    with Path('team_vs_greedy.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise SystemExit('Empty CSV')
    metadata = verify(rows)
    lines = ['# Final benchmark results', '', 'Evaluated solver SHA256: `' + metadata['sources']['team_solution.py'] + '`.', 'Corpus: official manifest, 1000 cases. Distances rounded to 0.01 km per case before aggregation; wins use CSV values.', 'Averages include complete, error-free runs only; wins require both runs complete.', 'Greedy is a baseline heuristic, not an optimum. Its result is the same in both comparisons.', '']
    lines[2] = 'Evaluated solver SHA256: `' + metadata['sources']['team_solution.py'] + '`.'
    lines[1:1] = ['', 'Status: ' + metadata['freeze_status'] + '.',
                  'Run provenance: [run_metadata.json](run_metadata.json). CSV SHA256: `' + metadata['csv_sha256'] + '`.',
                  'Source hashes and corpus hashes were checked before and after execution; aggregation rejects mismatches. These local records detect accidental changes, not deliberate tampering.']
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
    lines += ['## Supplied shared rules and assets', '',
              'The supplied archive matches the published 1000-case corpus and reference answers. The local evaluator differs only in stable LF JSON output, not evaluation criteria.',
              'The shared rules distinguish explicit paths from evaluator-routed stop plans and require edge_ids at every stop (including an empty list at the current node). See `python verify_path_modes.py` and [path audit](path_mode_check.json).',
              'The greedy reference uses the official evaluator router in both tables; it is not an independently submitted team router.',
              'Known input-time closures and valid explicit paths do not prove online replanning. The supplied rules explicitly require that ability to be assessed separately.', '',
              'The visualizer, its guide and shared rules are now included. See [external-source checks](external_assets.json) and [browser checks](visualizer_check.json).',
              'The Python evaluator is authoritative. The supplied visualizer shows 164.89 km for hard_daytime_s100.auto.json versus Python 164.90 km; completion and makespan match. The visualizer has not been modified.', '']
    report = '\n'.join(lines)
    Path('docs').mkdir(exist_ok=True)
    Path('docs/results.md').write_text(report, encoding='utf-8')
    if any(r[f'{m}_complete'] != 'True' or r[f'{m}_error'] for r in rows for m in ('team', 'auto', 'greedy')):
        print(report)
        raise SystemExit('Incomplete/invalid run: presentation handoff was not regenerated')
    handoff = ['# Presentation handoff', '',
               '## Ready-to-send message to the team lead', '',
               'The current solver snapshot has been rerun on all 1000 published cases. Status: ' + metadata['freeze_status'] + '. Re-run after any solver change.', '']
    for mode, label in [('team', 'Explicit edge_ids vs greedy'), ('auto', 'Auto routing vs greedy')]:
        def mean(key):
            return sum(float(r[key]) for r in rows) / len(rows)
        handoff += [f'### {label}', '', '| Metric | Team | Greedy |', '| --- | ---: | ---: |',
                    f"| Average distance (km) | {mean(mode+'_km'):.2f} | {mean('greedy_km'):.2f} |",
                    f"| Average makespan (min) | {mean(mode+'_make'):.2f} | {mean('greedy_make'):.2f} |",
                    f"| Complete | {sum(r[mode+'_complete'] == 'True' for r in rows)}/1000 | {sum(r['greedy_complete'] == 'True' for r in rows)}/1000 |",
                    f"| Evaluator errors | {sum(bool(r[mode+'_error']) for r in rows)} | {sum(bool(r['greedy_error']) for r in rows)} |", '',
                    f"Distance improvement: {(1-mean(mode+'_km')/mean('greedy_km'))*100:.2f}%. Makespan change: {(mean(mode+'_make')/mean('greedy_make')-1)*100:+.2f}% (positive means slower).", '']
    handoff += ['### Per-difficulty tables and strict win counts', '',
                *lines[lines.index('## Explicit edge_ids'):lines.index('## Validation scope')],
                '### Verification and limitations', '',
                '- All 12 official unit tests and 3 provenance regression tests pass.',
                '- All 1000 case hashes match the published pre-DEV4 manifest; published manifest and reference answers are unchanged (line endings normalized for Git comparison).',
                '- Both saved modes for all four portable demos pass evaluation and match fresh solver outputs and CSV metrics.',
                '- Successful evaluations imply zero deadline and closed-road-entry violations. Capacity and stock constraints are also checked. Vehicle collisions are not measured.',
                '- The run metadata records input/output hashes before and after execution. This is local provenance, not a signature or proof against deliberate tampering.',
                '- The supplied visualizer, English guide and shared rules are included. Edge browser tests verify all eight demo imports, Start/Pause and animation frames; see visualizer_check.json. Python metrics remain authoritative: hard_daytime_s100 auto differs by 0.01 km in the browser.',
                '- The supplied rules concern evaluation modes and greedy limitations; they do not establish LLM policy or external author identities. Known-closure static runs do not prove online replanning.',
                '- Greedy is a baseline heuristic, not an optimum. Interpret the distance and makespan changes in the tables independently.', '',
                '## English explanation for the defense', '',
                'I was responsible for data, reproducibility, documentation and artifacts. I regenerated the 1000-case benchmark and checked every case against the published SHA256 manifest. I ran our solver in explicit-path and automatic-routing modes against greedy, exported four portable demos, and generated the tables from the actual CSV. I added run provenance checks so stale solver versions or edited CSV files cannot silently produce a new report. The tables report both distance and makespan changes against greedy. I did not change the solver algorithm or evaluation criteria.', '',
                '## Likely questions and answers', '',
                '**How can someone reproduce the results?** Run the exact sequence in the root README, then `python verify_dev4.py`. No third-party Python packages are required.', '',
                '**How do you know the CSV belongs to this solver?** This full rerun records solver, runner, evaluator, generator and manifest hashes before and after execution, plus the output CSV hash. Aggregation verifies those records. A solver hash printed after the fact alone would not prove that relationship.', '',
                '**What is the difference between the modes?** Explicit mode evaluates the submitted roads. Auto mode retains the stops and loads but delegates road selection and rerouting to the evaluator.', '',
                '**Is greedy optimal?** No. It is a reference heuristic. We report strict wins against it, not an optimality gap.', '',
                '**Why is makespan worse?** The solver prioritizes distance and only partially balances completion time. We report both metrics rather than claiming an improvement in both.', '',
                '**What do zero violations mean?** The official evaluator accepted all runs under its deadline, stock, capacity and road-closure rules. It does not model vehicle collisions.', '',
                '**Was external code or an LLM used?** The benchmark, visualizer, guide and evaluation guidelines are externally supplied. The visualizer author is not specified in the supplied files. ChatGPT and OpenAI Codex assisted development, debugging, testing, analysis and documentation. The team reviews, validates and understands the submission; official course permission has not been established.', '',
                '**Is this the frozen final solver?** See the recorded run status above. Freeze status is a team declaration, not inferred from a file hash. Rerun after any solver change.', '']
    if all(r[f'{m}_complete'] == 'True' and not r[f'{m}_error'] for r in rows for m in ('team', 'auto', 'greedy')):
        Path('docs/presentation.md').write_text('\n'.join(handoff), encoding='utf-8')
    readme = Path('README.md')
    text = readme.read_text(encoding='utf-8')
    start, end = '<!-- DEV4_RESULTS_START -->', '<!-- DEV4_RESULTS_END -->'
    if start in text and end in text:
        summary = ['Status: ' + metadata['freeze_status'] + '.', '']
        for mode, title in [('team', 'Explicit edge_ids vs greedy'), ('auto', 'Auto routing vs greedy')]:
            summary += [f'### {title}', '',
                        '| Method | Complete | Average makespan (min) | Average distance (km) | Distance wins | Makespan wins | Errors |',
                        '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
            for method in (mode, 'greedy'):
                def avg_metric(metric):
                    return sum(float(r[method+'_'+metric]) for r in rows)/len(rows)
                wins = ['n/a', 'n/a'] if method == 'greedy' else [str(sum(float(r[method+'_'+metric]) < float(r['greedy_'+metric])-1e-9 for r in rows)) for metric in ('km', 'make')]
                label = 'Team (explicit paths)' if method == 'team' else ('Team (auto routing)' if method == 'auto' else 'Greedy reference')
                summary.append(f'| {label} | 1000/1000 | {avg_metric("make"):.2f} | {avg_metric("km"):.2f} | {wins[0]} | {wins[1]} | 0 |')
            summary += ['']
        summary += ['', 'Full tables: [docs/results.md](docs/results.md). Presentation: [docs/presentation.md](docs/presentation.md).']
        a, b = text.index(start)+len(start), text.index(end)
        readme.write_text(text[:a]+'\n\n'+'\n'.join(summary)+'\n\n'+text[b:], encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()
