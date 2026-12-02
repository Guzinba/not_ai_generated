# Presentation handoff

## Ready-to-send message to the team lead

The current solver snapshot has been rerun on all 1000 published cases. Status: Team-confirmed freeze (asserted with --frozen). Re-run after any solver change.

### Explicit edge_ids vs greedy

| Metric | Team | Greedy |
| --- | ---: | ---: |
| Average distance (km) | 96.73 | 101.24 |
| Average makespan (min) | 71.57 | 65.71 |
| Complete | 1000/1000 | 1000/1000 |
| Evaluator errors | 0 | 0 |

Distance improvement: 4.45%. Makespan change: +8.92% (positive means slower).

### Auto routing vs greedy

| Metric | Team | Greedy |
| --- | ---: | ---: |
| Average distance (km) | 96.78 | 101.24 |
| Average makespan (min) | 71.63 | 65.71 |
| Complete | 1000/1000 | 1000/1000 |
| Evaluator errors | 0 | 0 |

Distance improvement: 4.40%. Makespan change: +9.00% (positive means slower).

### Per-difficulty tables and strict win counts

## Explicit edge_ids

| Difficulty | N | Complete | Make (min) | Km | Greedy make | Greedy km | Km wins | Make wins | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| easy | 331 | 331/331 | 24.96 | 17.07 | 24.99 | 18.39 | 168/331 | 116/331 | 0 |
| medium | 330 | 330/330 | 66.89 | 67.71 | 61.83 | 71.80 | 188/330 | 120/330 | 0 |
| hard | 330 | 330/330 | 124.81 | 208.23 | 112.10 | 216.46 | 201/330 | 125/330 | 0 |
| edge | 9 | 9/9 | 5.33 | 2.96 | 5.33 | 2.96 | 0/9 | 0/9 | 0 |
| ALL | 1000 | 1000/1000 | 71.57 | 96.73 | 65.71 | 101.24 | 557/1000 | 361/1000 | 0 |

## Auto routing (stop plan only)

| Difficulty | N | Complete | Make (min) | Km | Greedy make | Greedy km | Km wins | Make wins | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| easy | 331 | 331/331 | 25.04 | 17.13 | 24.99 | 18.39 | 161/331 | 112/331 | 0 |
| medium | 330 | 330/330 | 66.95 | 67.75 | 61.83 | 71.80 | 189/330 | 119/330 | 0 |
| hard | 330 | 330/330 | 124.84 | 208.27 | 112.10 | 216.46 | 201/330 | 125/330 | 0 |
| edge | 9 | 9/9 | 5.33 | 2.96 | 5.33 | 2.96 | 0/9 | 0/9 | 0 |
| ALL | 1000 | 1000/1000 | 71.63 | 96.78 | 65.71 | 101.24 | 551/1000 | 356/1000 | 0 |

### Verification and limitations

- All 12 official unit tests and 3 provenance regression tests pass.
- All 1000 case hashes match the published pre-DEV4 manifest; published manifest and reference answers are unchanged (line endings normalized for Git comparison).
- Both saved modes for all four portable demos pass evaluation and match fresh solver outputs and CSV metrics.
- Successful evaluations imply zero deadline and closed-road-entry violations. Capacity and stock constraints are also checked. Vehicle collisions are not measured.
- The run metadata records input/output hashes before and after execution. This is local provenance, not a signature or proof against deliberate tampering.
- The supplied visualizer, English guide and shared rules are included. Edge browser tests verify all eight demo imports, Start/Pause and animation frames; see visualizer_check.json. Python metrics remain authoritative: hard_daytime_s100 auto differs by 0.01 km in the browser.
- The supplied rules concern evaluation modes and greedy limitations; they do not establish LLM policy or external author identities. Known-closure static runs do not prove online replanning.
- Greedy is a baseline heuristic, not an optimum. Interpret the distance and makespan changes in the tables independently.

## English explanation for the defense

I was responsible for data, reproducibility, documentation and artifacts. I regenerated the 1000-case benchmark and checked every case against the published SHA256 manifest. I ran our solver in explicit-path and automatic-routing modes against greedy, exported four portable demos, and generated the tables from the actual CSV. I added run provenance checks so stale solver versions or edited CSV files cannot silently produce a new report. The tables report both distance and makespan changes against greedy. I did not change the solver algorithm or evaluation criteria.

## Likely questions and answers

**How can someone reproduce the results?** Run the exact sequence in the root README, then `python verify_dev4.py`. No third-party Python packages are required.

**How do you know the CSV belongs to this solver?** This full rerun records solver, runner, evaluator, generator and manifest hashes before and after execution, plus the output CSV hash. Aggregation verifies those records. A solver hash printed after the fact alone would not prove that relationship.

**What is the difference between the modes?** Explicit mode evaluates the submitted roads. Auto mode retains the stops and loads but delegates road selection and rerouting to the evaluator.

**Is greedy optimal?** No. It is a reference heuristic. We report strict wins against it, not an optimality gap.

**Why is makespan worse?** The solver prioritizes distance and only partially balances completion time. We report both metrics rather than claiming an improvement in both.

**What do zero violations mean?** The official evaluator accepted all runs under its deadline, stock, capacity and road-closure rules. It does not model vehicle collisions.

**Was external code or an LLM used?** The benchmark, visualizer, guide and evaluation guidelines are externally supplied. The visualizer author is not specified in the supplied files. ChatGPT and OpenAI Codex assisted development, debugging, testing, analysis and documentation. The team reviews, validates and understands the submission; official course permission has not been established.

**Is this the frozen final solver?** See the recorded run status above. Freeze status is a team declaration, not inferred from a file hash. Rerun after any solver change.
