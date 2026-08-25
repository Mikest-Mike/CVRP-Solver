# CVRP-Solver

Self-written solvers and heuristics for the **Capacitated Vehicle Routing Problem (CVRP)**, built from scratch as a hands-on learning project rather than using existing libraries.

## Problem

CVRP: given a depot, a set of customers with demands, and vehicles with limited capacity, find a set of routes (each starting/ending at the depot) that serve all customers at minimum total distance, without exceeding vehicle capacity.

Instances are taken from [CVRPLIB](https://galgos.inf.puc-rio.br/cvrplib/en/instances) (`A-*` and `X-*` sets).

## Structure

Instances and code currently live in the same directory (no separate `data/` folder yet — a possible future cleanup).

| File | Purpose |
|---|---|
| `parser.py` | Parses `.vrp` instance files (dimension, capacity, coordinates, demands) and builds the distance matrix; also parses `.sol` reference files and verifies their cost |
| `Heuristics.py` | Nearest Neighbor construction, 2-opt, Relocate, and Simulated Annealing (with neighborhood moves for both 2-opt and Relocate) |
| `validator.py` | Validates a solution's feasibility (capacity, coverage, duplicates, route count) and computes its total cost |
| `check_and_test.py` | Runs the full pipeline (construct → improve → validate) on a set of instances and reports the gap to the best known solution |
| `metrics.py` | Solution cost helpers (e.g. `check_full_sum`) used across the other modules |
| `experiments.py` | **Entry point.** Runs `trying_files_SA` (Nearest Neighbor + Simulated Annealing + local search) over the instance list |
| `*.vrp` / `*.sol` | CVRPLIB problem instances and their reference solutions |

## What's implemented

- `.vrp` / `.sol` file parsing, distance matrix computation (TSPLIB-style rounding)
- Nearest Neighbor constructive heuristic
- Local search: 2-opt (within routes) and Relocate (between routes)
- Simulated Annealing with 2-opt/Relocate neighborhoods and an auto-estimated starting temperature
- Solution validator (capacity, coverage/duplicates, route count) and gap-to-best-known reporting

## Roadmap

- [ ] Clarke-Wright savings heuristic
- [ ] MILP model comparison (Pyomo/PuLP via CBC/HiGHS)
- [ ] Benchmark against OR-Tools / Gurobi / VROOM / HGS-CVRP
- [ ] Possibly extend to VRPTW / PDPTW or real-world (OSM) data

## Usage

```bash
python experiments.py
```

Runs Nearest Neighbor + Simulated Annealing + local search on the instances listed in `experiments.py`, validates each solution, and prints the gap to the best known solution for each instance.
