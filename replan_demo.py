"""Replay a stop plan with road closures revealed during the journey."""
import argparse
import json
from pathlib import Path

from team_solution import Graph, solve_case
from benchmarks_v2.benchmark import evaluate


def replay(case):
    graph = Graph(case)
    solution, _ = solve_case(dict(case, events=[]))
    events = sorted(case["events"], key=lambda event: event["at_minute"])
    trucks = {v["id"]: v for v in case["trucks"]}
    stations = {s["id"]: s["node_id"] for s in case["stations"]}
    log = []
    for route in solution["routes"]:
        truck = trucks[route["truck_id"]]
        node = truck["start_node_id"]
        minute = 0
        for stop in route["stops"]:
            destination = stations[stop["station_id"]]
            path = list(stop["edge_ids"])
            travelled = []
            while node != destination:
                closed = {edge for event in events if event["at_minute"] <= minute
                          for edge in event["edge_ids"]}
                blocked = closed.intersection(path)
                if blocked:
                    arrivals, _, parents = graph.dijkstra(node, minute, [(minute, closed)])
                    if destination not in arrivals:
                        raise ValueError(f"No detour from {node} to {destination}")
                    detour = graph.path_ids(parents, node, destination)
                    log.append(dict(at_minute=minute, truck_id=truck["id"], node_id=node,
                                    station_id=stop["station_id"], closed_edge_ids=sorted(blocked),
                                    old_edge_ids=path.copy(), new_edge_ids=detour.copy()))
                    path = detour
                edge = graph.edges[path.pop(0)]
                travelled.append(edge["id"])
                minute += graph.travel(edge)
                node = edge["to"]
            stop["edge_ids"] = travelled
    result = evaluate(case, solution)
    if not result["complete"]:
        raise ValueError("Replayed plan did not complete all deliveries")
    return solution, {"reroutes": sorted(log, key=lambda entry: entry["at_minute"])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    solution, log = replay(json.loads(args.case.read_text()))
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in [("solution", solution), ("reroutes", log)]:
        (args.output / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")
