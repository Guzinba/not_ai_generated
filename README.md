# not_ai_generated

Smart rebalancing and routing of shared scooters: Introduction to AI (Fall 2026) hackathon prototype.

## Team and responsibilities

| Member | IU email | Role |
| --- | --- | --- |
| Saveliy Gusev | [s.gusev@innopolis.university](mailto:s.gusev@innopolis.university) | Team Lead — Presentation and Q&A |
| Amira Khaliulova | [a.khaliullova@innopolis.university](mailto:a.khaliullova@innopolis.university) | DEV 1 — Git, CI and Repository Management |
| Davlat Islamov | [d.islamov@innopolis.university](mailto:d.islamov@innopolis.university) | DEV 2 — Solver Optimization |
| Daria Gorshkova | [d.gorshkova@innopolis.university](mailto:d.gorshkova@innopolis.university) | DEV 3 — Reactive Replanning and Visualization |
| Dilya Akhmerova | [d.akhmerova@innopolis.university](mailto:d.akhmerova@innopolis.university) | DEV 4 — Data, Reproducibility and Documentation |

All five team members actively contributed to the project.

Inactive members: None.

## Problem

Rebalance 150-200 scooters across stations on a weighted road graph using 2-5 initially
empty vans of capacity 10. Respect stock, capacity, known road closures and the deadline.
Report total distance and makespan (the last van finish time). Loading is instantaneous;
returning to a depot is not required by the benchmark.

## Setup and repository layout

Python 3.10+; verified with Python 3.11.4. The solver and evaluator use only the standard library.
The optional browser test requires Microsoft Edge or a Chromium-compatible browser.

- `team_solution.py`: the team solver.
- `benchmarks_v2/`: external evaluator, generator, published manifest, 1000 cases and reference answers.
- `run_team.py`: evaluates explicit paths, auto routing and the greedy reference.
- `aggregate_summary.py`: regenerates this README's result tables, `docs/results.md` and `docs/presentation.md`.
- `team_vs_greedy.csv`: reproducible per-case results.
- `artifact_provenance.py`, `docs/run_metadata.json`: source, corpus and CSV integrity checks.
- `refresh_dev4.py`: the complete DEV4 refresh sequence.
- `export_solutions.py`: exports solutions and optional portable input cases.
- `examples/final/`: four portable demos, each with `.case.json`, `.json` and `.auto.json`.
- `examples/replanning/`: separate DEV3 replanning demos and logs.
- [vizualizator.html](vizualizator.html): the supplied browser visualizer.
- [VIZUALIZATOR_GUIDE.md](VIZUALIZATOR_GUIDE.md): the supplied English guide.
- [uniform_rules_for_everyone.txt](uniform_rules_for_everyone.txt): supplied evaluation guidelines, preserved verbatim in Russian.

## How to reproduce the numbers in the slides

Run from the repository root:

```sh
python refresh_dev4.py --frozen
```

The flag records the release designation supplied by the team/user; it does not freeze files
or independently establish a team decision. Without a confirmed designation, omit `--frozen`.
The recorded run used it at the user's request after the team described the solver as likely final.

The refresh regenerates the corpus, protects manifest/reference content, runs unit tests,
evaluates all 1000 cases in three modes, audits explicit/auto fields on fresh solutions,
exports four portable demos, regenerates all result documents and checks reproducibility.
It stops on a failed stage and does not commit, push or merge.
The separate path-mode audit requires another solver pass.

To include actual browser imports and playback checks on a machine with Edge installed:

```sh
python refresh_dev4.py --frozen --browser-check
```

The individual steps are:

```sh
python benchmarks_v2/generate.py
python -m unittest discover -s benchmarks_v2 -p "test_*.py"
python -m unittest test_artifact_provenance
python run_team.py benchmarks_v2/cases --frozen
python verify_path_modes.py
python export_solutions.py benchmarks_v2/cases examples/final --ids easy_daytime_s46 medium_morning_s11 hard_daytime_s100 edge_closure_detour --include-cases
python verify_visualizer.py
python aggregate_summary.py
python verify_dev4.py
```

`verify_visualizer.py` is optional when a browser is unavailable. For another Chromium
installation, use `python verify_visualizer.py --browser PATH_TO_BROWSER`.

All 1000 regenerated case SHA256 values are checked against the published manifest.
`verify_dev4.py` also compares the manifest and reference answers with pre-DEV4 commit
`acc9093`, verifies CSV coverage and provenance, and evaluates the saved portable demos.
Input/source hashes are checked before and after the benchmark; the CSV hash is recorded
at execution time. Aggregation rejects changed inputs or CSV bytes. These local records
protect against accidental drift, not deliberate tampering.

Distances are rounded to 0.01 km per case before averaging and strict win comparisons;
makespans retain evaluator precision. After a solver change, rerun the full refresh.
Do not use earlier reports as the output of a failed refresh.

## Benchmark results

<!-- DEV4_RESULTS_START -->

Status: Team-confirmed freeze (asserted with --frozen).

### Explicit edge_ids vs greedy

| Method | Complete | Average makespan (min) | Average distance (km) | Distance wins | Makespan wins | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Team (explicit paths) | 1000/1000 | 71.57 | 96.73 | 557 | 361 | 0 |
| Greedy reference | 1000/1000 | 65.71 | 101.24 | n/a | n/a | 0 |

### Auto routing vs greedy

| Method | Complete | Average makespan (min) | Average distance (km) | Distance wins | Makespan wins | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Team (auto routing) | 1000/1000 | 71.63 | 96.78 | 551 | 356 | 0 |
| Greedy reference | 1000/1000 | 65.71 | 101.24 | n/a | n/a | 0 |


Full tables: [docs/results.md](docs/results.md). Presentation: [docs/presentation.md](docs/presentation.md).

<!-- DEV4_RESULTS_END -->

## Evaluation modes and limitations

The two team modes have separate comparison tables, as described in the supplied guidelines:

- **Explicit edge_ids:** every stop includes the actual road list, including `[]` when
  already at the stop node. Connectivity, timing and closure at entry are checked.
- **Auto routing:** edge_ids is absent; the evaluator chooses roads for the same stop plan.

`verify_path_modes.py` independently checks all 1000 fresh plans because the official
evaluator itself permits omitted edge_ids. The greedy reference uses the official evaluator
router in both comparisons; it is a baseline, not another team's submitted router.
All runs use the same corpus, deadlines and evaluator version.

**Greedy is a baseline heuristic, not an optimum.** Its supplied counterexample was
reproduced: easy_daytime_s11 uses 18.30 km / 22.96 min; swapping the two van routes gives
18.15 km / 23.46 min. Both are complete and meet the deadline.

Successful evaluations establish compliance with deadline, stock, capacity and closed-road-entry
rules. The evaluator does not model vehicle collisions. Known input-time closures and valid
static paths do not prove online replanning in response to newly revealed events; DEV3
replanning demonstrations must be assessed separately. No combined distance/time ranking is claimed.

## Methodology

1. Compute station imbalance and transfer tasks in chunks of at most 10 scooters.
2. Build two heuristic candidates: nearest-donor pairing with earliest-finish assignment,
   and dynamic donor/van selection based on delivery finish time and distance tie-breaking.
3. Use closure-aware time-dependent Dijkstra for legs and submit explicit edge_ids.
4. Prefer deadline-feasible candidates. Compare minimum distance with a normalized score
   weighted 70% distance and 30% makespan; choose the balanced candidate only when it has
   lower makespan and distance within 10% of the minimum-distance candidate.
5. Local search attempts makespan reductions, allowing up to 5 km extra distance per
   accepted step. Accept an improved complete plan only after official evaluation;
   otherwise retain the selected original candidate. Batch reporting evaluates every plan.

## Single-case solutions and portable demos

The single-case solver requires an existing output parent directory (`examples/` is included):

```sh
python team_solution.py benchmarks_v2/cases/easy_daytime_s46.json examples/s46.json --eval
python benchmarks_v2/benchmark.py evaluate benchmarks_v2/cases/easy_daytime_s46.json examples/s46.json
```

It writes `examples/s46.json` and `examples/s46_auto.json`. The batch exporter uses
`.auto.json` instead of `_auto.json` and creates its output directory:

```sh
python export_solutions.py benchmarks_v2/cases solutions
python benchmarks_v2/benchmark.py solve benchmarks_v2/cases/easy_daytime_s46.json --output solutions/greedy_s46.json
```

`solutions/`, `out/` and Python caches are gitignored. The pre-existing `examples.zip`
was preserved and is not needed for reproduction.

Open [vizualizator.html](vizualizator.html), choose matching files such as
`examples/final/edge_closure_detour.case.json` and `examples/final/edge_closure_detour.json`,
then press Start. Use `.auto.json` for evaluator routing. These saved demos do not require
`benchmarks_v2/cases/` to load. Follow the [visualizer guide](VIZUALIZATOR_GUIDE.md).

## External files and browser validation

The supplied HTML, guide and rules are included with standard filenames and unchanged contents.
The benchmark ZIP was compared without replacing the working evaluator, manifest or reference
answers. All 1000 case hashes and reference answers match; the manifest and generator match.
The sole evaluator difference is the existing LF JSON writer fix for stable bytes on Windows
and Unix; evaluation criteria are unchanged. See [external asset checks](docs/external_assets.json).

The saved Edge test covers all eight demo file imports, completion, makespan, reroutes,
Start/Pause, animation clock advancement and canvas rendering. Repeat it with:

```sh
python verify_visualizer.py
```

See [browser evidence](docs/visualizer_check.json). **Python evaluator metrics are authoritative.**
For `hard_daytime_s100.auto.json`, the supplied visualizer shows 164.89 km versus Python
164.90 km; makespan and completion match. The other seven demo distances match. No visualizer
changes were made. For edge_closure_detour, explicit mode has zero automatic reroutes and
auto has one. Browser smoke tests do not certify an interactive online solver interface.

## External code and acknowledgements

- `benchmarks_v2/`: external benchmark suite used for evaluation and reproducibility.
- `vizualizator.html`: externally supplied visualization tool used to demonstrate scooter
  rebalancing, vehicle routes and road closures. The original author is not specified in the supplied files.
- `VIZUALIZATOR_GUIDE.md`: instructions for importing and validating solutions.
- `uniform_rules_for_everyone.txt`: common evaluation guidelines.
- Python standard library: used for implementation, evaluation and data processing.

## LLM usage

LLM-based tools, including ChatGPT and OpenAI Codex, were used to assist with development,
debugging, testing, data analysis and documentation.

The team is responsible for reviewing, validating and understanding the submitted implementation.
This disclosure does not claim that LLM use is permitted by official course rules; that policy
has not been confirmed by the supplied material.

## DEV4 audit and presentation

- [Results and per-difficulty tables](docs/results.md).
- [Team-lead message, English defense explanation and Q&A](docs/presentation.md).
- [DEV4 requirement audit](docs/dev4_checklist.md).
- [All-case explicit/auto audit](docs/path_mode_check.json).
- [Origin solver comparison](docs/origin_solver_check.json).

The recorded solver matched fetched origin/main `acc9093` after LF/CRLF normalization.
The run metadata records the actual local solver bytes executed. All five members and
participation status above were supplied by the team. The visualizer author is unspecified;
no author identity or official LLM permission has been invented.
