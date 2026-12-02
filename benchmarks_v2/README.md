# Scooter rebalancing benchmarks, version 2

This externally supplied benchmark contains 1000 synthetic weekday scenarios: 331 easy,
330 medium, 330 hard and 9 hand-worked edge cases. Ordinary scenarios have 150?200
scooters and 2?5 initially empty vans with capacity 10. Roads form a directed graph;
each edge has distance and travel times for morning, daytime, evening and night.

This English documentation replaces the supplied Russian guide and corrects CLI paths.
Evaluator criteria and reference answers are unchanged. The JSON writer explicitly uses
LF line endings on all operating systems to preserve published SHA256 values.

## Commands from the repository root

```sh
python benchmarks_v2/generate.py
python -m unittest discover -s benchmarks_v2 -p "test_*.py"
python benchmarks_v2/benchmark.py solve benchmarks_v2/cases/easy_morning_s11.json --output solutions/greedy.json
python benchmarks_v2/benchmark.py evaluate benchmarks_v2/cases/easy_morning_s11.json solutions/greedy.json
python benchmarks_v2/benchmark.py run --output out/baseline.csv
```

The generator accepts `--count 250 --output out/custom` or `--seeds 101 202 303`.
Use a fresh directory for a custom corpus. The manifest records SHA256 for every input.
The baseline runner evaluates no-op and greedy; greedy is a baseline heuristic, not an optimum.

## Case and solution format

Cases contain `nodes`, directed `edges` (`id`, `from`, `to`, `distance_km`, period-keyed
`travel_minutes`), `stations` (`id`, `node_id`, `available`, `target`), `trucks`
(`id`, `start_node_id`, `capacity`, `initial_load`), closure `events` (`at_minute`,
`edge_ids`), `period` and `deadline_minutes`. Target stock totals equal initial totals.
Pickup and unloading are instantaneous; returning to base is not required by default.

Solutions contain `routes`, each with `truck_id` and ordered `stops`. Each stop has
`station_id`, optional `pickup`, `drop` and `edge_ids`. Unloading precedes pickup.
Explicit paths are checked for connectivity, travel time and closure at entry. Without
`edge_ids`, the evaluator chooses roads and can reroute at junctions. A van already on
an edge when it closes can finish traversing that edge.

## Metrics

`makespan_minutes` is the last van finish time; `distance_km` is total driven distance.
`vehicle_minutes` sums van times. `complete` requires all targets met, all stops served
and empty vans. `unmet_target` is remaining deficit. Routes include visits, actual edge
traversals with entry/exit times, load, unserved stops and automatic reroutes.
Deadlines, stock, capacity and closed-road entry are enforced by the evaluator.
Parallel operation does not introduce a vehicle-collision metric.

For project results and provenance, see [results](../docs/results.md) and the root README.
