# not_ai_generated
Smart rebalancing and routing of shared scooters — Introduction to AI (Fall 2026) hackathon prototype.

## Team and responsibilities
| Member | IU email | Role |
| --- | --- | --- |
| [Name 1] | [email] | Team lead, presentation, repository management |
| [Name 2] | [email] | Routing: time-dependent Dijkstra, closure handling, edge_ids submission |
| [Name 3] | [email] | Allocation: donor-receiver pairing, van assignment, portfolio selection |
| [Name 4] | [email] | Evaluation harness: batch runner, aggregation, CSV artifacts |
| [Name 5] | [email] | Visualizer demo, documentation, edge-case testing |

Inactive members: [none / list explicitly per hackathon rules].

## Problem
150–200 scooters must be rebalanced across stations of a weighted city graph before the next
period (morning / daytime / evening / night). 2–5 vans, capacity 10, initially empty.
Roads close at known minutes (accidents, repairs). Objective: resolve all imbalances,
minimize total distance, respect capacity and deadline. Metrics: makespan (max van finish
time) and total distance.

## Repository layout
- `benchmarks_v2/` — official benchmark suite v2: `benchmark.py` (evaluator CLI),
  `generate.py` (deterministic corpus generator), `manifest.json` (sha256 fingerprints),
  `reference/` (reference solutions), `results/` (no_op and greedy baselines).
  `benchmarks_v2/cases/` is NOT committed; regenerate it (see below).
- `team_solution.py` — our solver: portfolio of two heuristics + closure-aware routing.
- `run_team.py` — batch evaluation of our solution vs greedy over the whole corpus.
- `aggregate_summary.py` — per-difficulty aggregation of `team_vs_greedy.csv`.
- `team_vs_greedy.csv` — committed per-case results of the final run.
- `examples/` — sample Solution JSONs for the visualizer demo.
- `vizualizator.html`, `VIZUALIZATOR_GUIDE.md` — animation visualizer and its guide.
- `uniform_rules_for_everyone.txt` — agreed evaluation modes for all teams.

## Setup
Python 3.10+; no third-party dependencies for the solver and the evaluator.

## Reproduce the corpus
    python benchmarks_v2/generate.py
    python -m unittest discover -s benchmarks_v2 -p "test_*.py"
`generate.py` recreates `benchmarks_v2/cases/` (1000 files); the unit tests verify every
file against the sha256 in `manifest.json`, so the regenerated corpus is identical to the
official one.

## Run the solver on a single case
    python team_solution.py benchmarks_v2/cases/easy_daytime_s46.json examples/s46.json --eval
Prints per-van finish time and distance, then evaluator metrics
(complete / makespan / distance / unmet / reroutes).

## Full benchmark vs greedy
    python run_team.py benchmarks_v2/cases
    python aggregate_summary.py
`run_team.py` writes `team_vs_greedy.csv` with three columns per case: team (submitted
edge_ids), auto (stop-plan only, evaluator router), greedy baseline.

Final run summary (1000 cases, official evaluator):
- complete: 1000/1000 (easy 331, medium 330, hard 330, edge 9)
- team: avg makespan 81.31 min, avg distance 95.67 km
- greedy: avg makespan 65.71 min, avg distance 101.24 km
- team distance better on 648/1000 cases; team makespan better on 295/1000

## Getting solution files

Single case (writes the submitted-path solution and a stop-plan-only variant):

    python team_solution.py benchmarks_v2/cases/easy_daytime_s46.json solutions/easy_daytime_s46.json

This produces `solutions/easy_daytime_s46.json` (with explicit `edge_ids`, the mode used
for the main comparison table) and `solutions/easy_daytime_s46_auto.json` (stop plan only,
evaluator router). The `_auto` variant is what you load into the visualizer if you want to
see the evaluator's own reroute marker at a closure.

All 1000 cases at once:

    python export_solutions.py benchmarks_v2/cases solutions

Reference greedy baseline for any case:

    python benchmarks_v2/benchmark.py solve benchmarks_v2/cases/easy_daytime_s46.json greedy_s46.json

Verify any solution before submitting or loading into the visualizer:

    python benchmarks_v2/benchmark.py evaluate benchmarks_v2/cases/easy_daytime_s46.json solutions/easy_daytime_s46.json

Batch metrics (team vs greedy, both path modes) and per-difficulty summary:

    python run_team.py benchmarks_v2/cases
    python aggregate_summary.py

`team_vs_greedy.csv` (committed) holds per-case results of the final run.
`solutions/` is gitignored because it is fully reproducible with the commands above;
`examples/` keeps a few hand-picked solutions for the demo.

Visualizer: open `vizualizator.html`, load the case JSON and a solution JSON, press Start.
See `VIZUALIZATOR_GUIDE.md`.

## Methodology
1. Imbalance computation: delta = available - target per station; transfer tasks in chunks <= 10.
2. Two candidate planners: (a) nearest-donor pairing + earliest-finish van assignment
   (distance-oriented); (b) online greedy choice of (donor, van) per chunk by earliest
   delivery finish with km-per-scooter tie-break (time-oriented).
3. Closure-aware time-dependent Dijkstra for every leg: an edge is unusable if a closure
   event applies at or before the entry minute. Explicit `edge_ids` submitted for every leg.
4. Portfolio selection: among deadline-feasible candidates pick minimum total distance;
   fallback to minimum makespan if none feasible.
5. Every plan validated by `benchmarks_v2/benchmark.py evaluate` before reporting.

## Evaluation modes (per uniform_rules_for_everyone.txt)
- Main comparison table: full solutions with explicit `edge_ids` on every leg
  (evaluator checks connectivity, timing, and closure at entry).
- Secondary table: stop-plan only, evaluator router (`auto_*` columns of the CSV).
  The two modes answer different questions and are never mixed in one table.
- Same evaluator version, same manifest corpus, same deadlines for team and greedy.
- greedy is a baseline heuristic: feasible on the published corpus, not globally optimal
  (see `uniform_rules_for_everyone.txt`, worked example easy_daytime_s11).

## Visualizer
Open `vizualizator.html` in a browser, load a Case JSON from `benchmarks_v2/cases/` and a
Solution JSON from `examples/` (or any output of `team_solution.py`). Press Start to watch
vans drive; closures and reroute markers are shown. Details in `VIZUALIZATOR_GUIDE.md`.

## External code and acknowledgements
- `benchmarks_v2` suite: provided by the hackathon benchmark team (Week 14 slides).
- `vizualizator.html`: provided by [author / team name].
- LLM assistants were used within hackathon rules ("any technical stacks, LLMs, libraries
  are allowed"); all committed code was executed, reviewed and is understood by the team.

## Academic integrity
Prototype developed in a short time per hackathon rules; small bugs are acceptable,
core functionality works. No plagiarism (Lecture 1 rules).