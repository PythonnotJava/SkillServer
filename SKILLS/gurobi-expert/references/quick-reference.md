# gurobipy quick reference

```python
import gurobipy as gp
from gurobipy import GRB
```

| Operation | Python |
| --- | --- |
| Single continuous variable | `x = m.addVar(lb=0, ub=100, name="x")` |
| Signed variable | `d = m.addVar(lb=-GRB.INFINITY)` |
| Integer or binary | `m.addVar(vtype=GRB.INTEGER)` or `m.addVar(vtype=GRB.BINARY)` |
| Optional range | `GRB.SEMICONT` or `GRB.SEMIINT` with active bounds |
| Indexed variables | `flow = m.addVars(arcs, name="flow")` |
| Matrix variable | `x = m.addMVar(n, lb=0)` |
| Filtered sum | `flow.sum(i, "*")` |
| Weighted objective | `m.setObjective(flow.prod(cost), GRB.MINIMIZE)` |
| Maximize | `m.setObjective(profit, GRB.MAXIMIZE)` |
| Linear row | `m.addConstr(2*x + y <= 8, name="capacity")` |
| Indicator | `m.addConstr((z == 1) >> (x <= 8))` |
| Nonlinear result | `m.addConstr(y == gp.nlfunc.exp(x))` |
| Control time and gap | `m.Params.TimeLimit = 60` and `m.Params.MIPGap = 0.01` |
| Solve | `m.optimize()` or `m.optimize(callback)` |
| Inspect | `m.Status`, `m.SolCount`, `m.Runtime`, `m.printStats()` |
| Solution | `m.ObjVal`, `x.X` and `m.printQuality()` when `m.SolCount > 0` |
| MIP progress | `m.ObjBound`, `m.MIPGap`, `m.NodeCount` |
| Diagnose infeasibility | `m.computeIIS()` followed by `m.write("conflict.ilp")` |
| Read and write | `gp.read("instance.mps")` and `m.write("instance.lp")` |

Use status constants. `GRB.OPTIMAL` establishes optimality within tolerances. `GRB.TIME_LIMIT` may have an incumbent. `GRB.INFEASIBLE`, `GRB.UNBOUNDED`, and `GRB.INF_OR_UNBD` need different [diagnostic steps](infeasibility.md).

During a callback use `cbGet` for supported progress values, `cbGetSolution` at `MIPSOL`, and `cbGetNodeRel` at a solved `MIPNODE`. See the [callback examples](callbacks.md) for the required checks.
