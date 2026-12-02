# Final benchmark results

Frozen solver SHA256: `a88150522d04670820fc58b10541cfe26b73dcd6e8f79fa5b19257f64f76d5d6`.
Corpus: official manifest, 1000 cases. Distances rounded to 0.01 km per case before aggregation; wins use CSV values.
Averages include complete, error-free runs only; wins require both runs complete.
Greedy is a baseline heuristic, not an optimum. Its result is the same in both comparisons.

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

## Validation scope

Successful official evaluation enforces deadlines, capacity, stock, path connectivity and road closures at entry. The CSV records errors for all three modes.
Closure violations mean entry into a closed road; the evaluator has no separate vehicle-collision metric.

Reproduce using README: How to reproduce the numbers in the slides.
