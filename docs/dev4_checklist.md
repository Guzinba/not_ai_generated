# DEV4 requirement audit

Final verification command: `python refresh_dev4.py --frozen` (completed successfully).
The flag was requested by the user after the team described the solver as likely final.
It records a release designation; it does not independently establish team consensus.

| Requirement | Result | Evidence |
| --- | --- | --- |
| Preserve existing DEV4 changes | Passed | Work remains on `docs/results`; fetch only, no pull, reset, merge, commit or push |
| Compare solver with fresh origin/main | Passed | `git fetch origin`; origin/main `acc90934602ef7322d6731a1e4072e416177df7e`; normalized source contents match; see `origin_solver_check.json` |
| Do not change solver or evaluation criteria | Passed | No working-tree diff for `team_solution.py` or `benchmarks_v2/benchmark.py` |
| Regenerate official corpus | Passed | 1000 cases; generator and unit tests completed |
| Published SHA256 | Passed | All 1000 input hashes match the pre-DEV4 manifest in commit `acc9093` |
| Protect manifest and reference answers | Passed | No content changes; LF/CRLF normalized for Git comparison |
| Official tests | Passed | 12/12 tests |
| Provenance regression tests | Passed | 3/3 tests |
| Unique case coverage | Passed | 1000 unique IDs, no missing or duplicate CSV rows |
| Explicit edge_ids | Passed | 1000/1000 complete, 0 evaluator errors |
| Auto routing | Passed | 1000/1000 complete, 0 evaluator errors |
| Greedy baseline | Passed | 1000/1000 complete, 0 evaluator errors |
| Deadline and closed-road-entry constraints | Passed | Successful official evaluation for all 3000 runs; zero violations under those rules |
| Solver/CSV/report provenance | Passed | Source and case hashes checked before/after run; CSV hash recorded and verified in `run_metadata.json` |
| Overall and per-difficulty tables | Passed | Generated `results.md`, `presentation.md` and README table |
| Wins and percentage changes | Passed | Strict CSV-value wins and aggregate percentage changes in `presentation.md` |
| Portable demos | Passed | Four input cases plus explicit/auto solutions; all 8 evaluated, fresh solves and CSV metrics match |
| Preserve DEV3 artifacts | Passed | No diff in `examples/replanning/` |
| Documentation language and commands | Passed | English documentation; CLI paths and reproduction sequence corrected |
| Greedy disclaimer | Passed | Baseline heuristic, not an optimum, stated in README and reports |
| External code and LLM disclosure | Passed | Supplied assets checked; visualizer author explicitly unspecified; ChatGPT/Codex usage disclosed without asserting official course permission |
| Team and participation | Passed | Five names, IU emails, DEV roles and active participation supplied by the team; inactive members: None |
| Ignore generated verification outputs | Passed | `out/`, `solutions/`, Python cache covered by existing `.gitignore` |
| Reproducible generated documentation | Passed | Reaggregation leaves results, presentation and README unchanged |
| Team-lead message and defense materials | Passed | `presentation.md`: two comparison tables, difficulty tables, explanation and Q&A |

## Remaining limitations and approval

- The supplied visualizer shows 164.89 km for hard_daytime_s100 auto versus Python 164.90 km. Python remains authoritative; no visualizer changes were made.
- The original visualizer author is not specified in the supplied files. This is disclosed explicitly; no identity is invented.
- Official course permission for LLM use remains unconfirmed. The team discloses its usage and takes responsibility for the submitted implementation; no permission claim is made.
- The recorded `--frozen` flag follows the user's requested release designation; it does not independently establish team consensus.
- Commit, push and merge require the user's confirmation and were not performed.

The external visualizer, guide and rules are present. All five team members, IU emails,
roles, active contribution and absence of inactive members are documented as supplied.

The pre-existing untracked `examples.zip` was preserved; it is not a required DEV4 artifact.
Raw SHA256 of the Git blob and local solver differ because of LF/CRLF; normalized contents
match. The benchmark metadata binds the actual local bytes that were executed.
No vehicle-collision constraint is measured by this evaluator; zero closure violations
must not be described as a collision-safety guarantee.

## Additional checks against the supplied material

- The provided benchmark ZIP matches all 1000 published input SHA256 values and reference answers. Its manifest and generator match the working suite. The evaluator difference is only LF serialization.
- Fresh solutions for all 1000 CSV cases were audited separately for explicit fields on every stop and no edge_ids in auto plans. They match all recorded three-mode metrics; see `path_mode_check.json`.
- The shared rules' greedy counterexample was reproduced (18.30 km vs 18.15 km after swapping routes, both complete).
- Headless Edge loaded actual files through FileReader, rendered the map, and exercised Start/Pause and the frame loop for all eight demos. See `visualizer_check.json`; one auto distance differs by 0.01 km.
- The supplied Russian rules are verbatim external evidence, not new instructions from the user; project-authored documentation remains English.
- Static runs know closures in advance and do not prove online reaction to newly revealed events. DEV3 artifacts remain unchanged.

## Final README and integration review

- Team names, email addresses (including the team-provided spelling of Amira's address), DEV roles and active participation are recorded as supplied. Inactive members: None.
- External acknowledgements identify the benchmark, visualizer, guide, rules and standard library. No benchmark-team identity, visualizer author or course permission has been inferred.
- ChatGPT and OpenAI Codex assistance is disclosed separately from course policy; the team takes responsibility for review, validation and understanding.
- Explicit and auto modes have separate comparison tables in README, results and presentation. Aggregation preserves this separation on regeneration.
- Existing standard filenames are used. No root files with a `(1)` suffix were present during the final review; original standard assets remain unchanged.
- Static tests are explicitly distinguished from online reactive replanning. DEV3 files remain unchanged.

Final all-case field audit: 39612 explicit stops and 39612 auto stops; 917 current-node stops verified with empty edge_ids. No missing or unexpected path fields; all three-mode metrics match the recorded CSV.
