# Portable final-solver demos

Four cases: easy daytime, medium morning, hard daytime, and the closure-detour edge case.
Each case has three files: `<id>.case.json` (input), `<id>.json` (explicit edge_ids), and
`<id>.auto.json` (same stops, evaluator routing). Both solutions were evaluated as complete
before export. These are fresh final-solver outputs; the separate replanning demos are retained.

Load matching case and solution files into the external course visualizer. The visualizer
itself is not included in this repository. No local generated corpus is needed for loading.

Regenerate with the export command in the root README. To verify a saved pair:

```sh
python benchmarks_v2/benchmark.py evaluate examples/final/edge_closure_detour.case.json examples/final/edge_closure_detour.json
python benchmarks_v2/benchmark.py evaluate examples/final/edge_closure_detour.case.json examples/final/edge_closure_detour.auto.json
```
