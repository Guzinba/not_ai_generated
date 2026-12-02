"""Verify an explicit van solution and its closure log with the official v2 evaluator."""

import argparse
import math
import sys
from pathlib import Path

from benchmarks_v2 import benchmark


def require(condition, message):
    if not condition:
        raise ValueError(message)


def path_end(edges, node, ids):
    require(isinstance(ids, list) and ids, "expected a nonempty list of edge IDs")
    for edge_id in ids:
        road = edges.get(edge_id)
        require(road and road["from"] == node, f"invalid edge {edge_id} from {node}")
        node = road["to"]
    return node


def check_log(case, replay, log):
    entries = log["reroutes"] if isinstance(log, dict) else log
    require(isinstance(entries, list) and entries, "demo must show at least one reroute")
    if isinstance(log, dict) and "case_id" in log:
        require(log["case_id"] == case["id"], "reroute log belongs to another case")
    roads = {e["id"]: e for e in case["edges"]}
    stations = {s["id"]: s["node_id"] for s in case["stations"]}
    vehicles = {r["truck_id"]: r for r in replay["routes"]}
    # Work backwards so a later closure may supersede an earlier detour on the same leg.
    following = {}
    seen_control = False
    for entry in sorted(entries, key=lambda e: e["at_minute"], reverse=True):
        tid, minute, node = entry["truck_id"], entry["at_minute"], entry["node_id"]
        require(type(minute) in (float, int) and math.isfinite(minute), "invalid decision time")
        route = vehicles[tid]
        steps = route["traversals"]
        start = next((i for i, t in enumerate(steps)
                      if abs(t["depart_minute"] - minute) <= benchmark.EPS
                      and roads[t["edge_id"]]["from"] == node), None)
        require(start is not None, f"{tid}: no departure from {node} at {minute}")
        visit = next(v for v in route["visits"] if v["edges_traversed"] > start)
        stop = visit["edges_traversed"]
        target = stations[visit["station_id"]]
        require(entry["station_id"] == visit["station_id"], f"{tid}: wrong destination")
        old, new = entry["old_edge_ids"], entry["new_edge_ids"]
        for path in (old, new):
            require(path_end(roads, node, path) == target, f"{tid}: wrong path endpoint")
        closed = {edge for event in case["events"] if event["at_minute"] <= minute + benchmark.EPS
                  for edge in event["edge_ids"]}
        blocked = closed.intersection(old)
        require(blocked, f"{tid}: old path contains no closed road")
        reported = entry["closed_edge_ids"]
        require(isinstance(reported, list) and len(reported) == len(blocked)
                and set(reported) == blocked, f"{tid}: reported closed edges disagree with the case")
        require(not closed.intersection(new), f"{tid}: detour contains an already closed road")
        next_start, next_old = following.get((tid, stop), (stop, []))
        require(next_start > start, f"{tid}: duplicate or unordered decision")
        # A subsequent decision's old plan must be the undriven suffix of this plan.
        driven = route["edge_ids"][start:next_start]
        require(new == driven + next_old, f"{tid}: detour disagrees with actual traversals")
        following[tid, stop] = (start, old)
        if (tid == "v0" and node == "X" and abs(minute - 2) <= benchmark.EPS
                and old == ["X_D"] and new == ["X_C", "C_D"]):
            seen_control = True
    if case["id"] == "edge_closure_detour":
        require(len(entries) == 1 and seen_control, "expected one v0 detour at X at minute 2")
    if case["id"] == "hard_daytime_s100":
        first = min(entries, key=lambda e: e["at_minute"])
        require(len(entries) == 5 and first["truck_id"] == "v0" and first["node_id"] == "n020"
                and abs(first["at_minute"] - 9.81) <= benchmark.EPS,
                "expected five logged detours, first v0 at n020 at minute 9.81")
    return len(entries)


def stop_plan(solution):
    return {"routes": [
        {"truck_id": route["truck_id"],
         "stops": [{k: v for k, v in stop.items() if k != "edge_ids"} for stop in route["stops"]]}
        for route in solution["routes"]
    ]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("case", "solution", "reroutes"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--auto-out", type=Path, help="write the stop plan for visualizer run 2")
    args = parser.parse_args()
    try:
        case, solution, log = (benchmark.read_json(path) for path in
                               (args.case, args.solution, args.reroutes))
        explicit = benchmark.evaluate(case, solution)
        require(all("edge_ids" in stop for route in solution["routes"] for stop in route["stops"]),
                "every stop in the submitted solution needs explicit edge_ids")
        require(explicit["complete"], f"incomplete deliveries; remaining deficit {explicit['unmet_target']}")
        count = check_log(case, explicit, log)
        print(f"PASS explicit | {case['id']} | {count} logged reroute(s) | "
              f"complete={explicit['complete']} | {explicit['makespan_minutes']:.2f} min | "
              f"{explicit['distance_km']:.2f} km | evaluator reroutes={explicit['reroute_count']}")
        if args.auto_out:
            require(args.auto_out.resolve() not in {p.resolve() for p in (args.case, args.solution, args.reroutes)},
                    "--auto-out must differ from the input files")
            auto = stop_plan(solution)
            result = benchmark.evaluate(case, auto)
            require(result["complete"], "automatic comparison did not complete deliveries")
            benchmark.write_json(args.auto_out, auto)
            print(f"PASS auto | {result['reroute_count']} evaluator reroute(s) | "
                  f"{result['makespan_minutes']:.2f} min | {result['distance_km']:.2f} km")
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
