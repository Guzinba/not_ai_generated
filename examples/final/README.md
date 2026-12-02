# Portable solver demos

Four cases: easy daytime, medium morning, hard daytime, and the closure-detour edge case.
Each case has three files: `<id>.case.json` (input), `<id>.json` (explicit edge_ids), and
`<id>.auto.json` (same stops, evaluator routing). Both solutions were evaluated as complete
before export. These are outputs of the currently evaluated solver snapshot; the separate replanning demos are retained.

Load matching case and solution files into the supplied `vizualizator.html` in the repository
root. No local generated corpus is needed for loading.

Regenerate with the export command in the root README. To verify a saved pair:

```sh
python benchmarks_v2/benchmark.py evaluate examples/final/edge_closure_detour.case.json examples/final/edge_closure_detour.json
python benchmarks_v2/benchmark.py evaluate examples/final/edge_closure_detour.case.json examples/final/edge_closure_detour.auto.json
```

The directory name does not certify a team freeze. See `docs/run_metadata.json` for the recorded run status. `python refresh_dev4.py` refreshes and checks all four demos; use `--frozen` only after team confirmation.

All eight saved solutions were smoke-tested in Edge using real file imports and playback controls. Python metrics remain authoritative: hard_daytime_s100 auto shows 164.89 km in the browser versus 164.90 km in Python. See `docs/visualizer_check.json` and run `python verify_visualizer.py` from the root to repeat the check.
