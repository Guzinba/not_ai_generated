# Replanning demo

Each folder contains the solution and reroute log supplied by Dasha, plus
`solution_auto.json`, which keeps the same stops and loads and lets the
evaluator choose the roads.

From the repository root, check both runs with the official Python evaluator:

```sh
python check_demo.py benchmarks_v2/cases/edge_closure_detour.json examples/replanning/edge_closure_detour/solution.json examples/replanning/edge_closure_detour/reroutes.json
python check_demo.py benchmarks_v2/cases/hard_daytime_s100.json examples/replanning/hard_daytime_s100/solution.json examples/replanning/hard_daytime_s100/reroutes.json
```

| Case | Logged detours | Complete | Distance (km) | Last delivery (min) |
| --- | ---: | --- | ---: | ---: |
| edge_closure_detour | 1 | yes | 4.90 | 8.00 |
| hard_daytime_s100 | 5 | yes | 164.89 | 100.94 |

For the live demo, open the shared `vizualizator.html` and load
`benchmarks_v2/cases/edge_closure_detour.json` as the case in both runs.

1. Load the small case's `solution.json` and press **Start**. Road `X_D` closes
   at minute 1. At minute 2, van `v0` reaches `X` and takes `X_C`, then `C_D`.
   Show the corresponding entry in `reroutes.json`. The evaluator reports zero
   automatic reroutes because the solution specifies every road.
2. Load `solution_auto.json` and press **Start** again. The evaluator now
   chooses the detour and reports one automatic reroute. Both runs finish in
   8 minutes and cover 4.90 km.

In the hard case, the first logged detour is by `v0` at `n020` at minute 9.81.
The stop-only run records zero automatic reroutes. Its distance is 164.90 km
in the official Python evaluator and 164.89 km in the shared visualizer.
