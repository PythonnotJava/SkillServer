# Advanced Python modeling

## Sparse variables and column generation

A scalar `addVar` accepts bounds, objective coefficient, type, name, and an optional column. Keep a mapping from the application's stable IDs to variable and constraint objects.

```python
# A route covers two requests. The master has one row per request.
column = gp.Column([1.0, 1.0], [cover["A"], cover["B"]])
route = model.addVar(obj=route_cost, column=column, name="route_AB")
```

Use an LP master for pricing with dual values. A final integer solve over the generated columns alone does not generally certify optimality for the original integer problem.

## Linear, quadratic, and general constraints

```python
units = model.addVars(items, lb=0, name="units")
active = model.addVars(items, vtype=GRB.BINARY, name="active")
capacity_rows = model.addConstrs(
    (units[i] <= upper[i] * active[i] for i in items), name="capacity"
)
total = gp.LinExpr([cost[i] for i in items], [units[i] for i in items])
squares = gp.quicksum(units[i] ** 2 for i in items)
model.addQConstr(squares <= radius ** 2, name="radius")
peak = model.addVar(name="peak")
model.addConstr(peak == gp.max_(*units.values()))
model.setObjective(total)
```

A general expression such as `gp.max_` takes variables. Bind a compound argument to a separate variable first. For nonlinear functions, see [result variables and domains](nonlinear.md).

## Indexed and matrix access

Use `flow.select(i, "*")` for matching variables, `flow.sum("*", j)` for a linear expression, and `flow.prod(cost)` for a weighted sum over matching keys. Call `flow.clean()` when you no longer need the auxiliary selection structures.

```python
import numpy as np
import scipy.sparse as sp

A = sp.csr_matrix([[2., 1.], [1., 3.]])
b = np.array([8., 9.])
c = np.array([3., 2.])
x = model.addMVar(2, lb=0, name="x")
model.addConstr(A @ x <= b, name="limit")
model.setObjective(c @ x, GRB.MAXIMIZE)
```

Check dimensions before relying on broadcasting. A one-element `MVar` can be converted with `.item()` when a scalar API expects a `Var`. Extract `x.X` once after a solution is available.

## Model lifecycle and environments

Use `model.getAttr("X", variables)` for a bulk read and `model.setAttr("UB", variables, bounds)` for a bulk edit. Read or write solver controls through `model.Params`. `reset()` discards solution information. `resetParams()` restores parameter defaults. Neither operation rebuilds the original formulation.

```python
with gp.Env(empty=True) as env:
    env.setParam("OutputFlag", 0)
    env.start()
    with gp.Model("trial", env=env) as trial:
        trial.Params.TimeLimit = 30
        # Build the instance here before solving.
```

Dispose models before their environment. Use a separate environment per concurrent worker as needed. A shared license or compute server may impose its own resource limits. Direct solver output to a dedicated `LogFile` for reproducible experiments.

## Starts, pools, and scenarios

- **MIP start**. Set `Start` on decisions you know. A partial start lets Gurobi complete the remaining values. Check the log for acceptance and diagnose inconsistent starts by fixing them in a copy.
- **Solution pool**. Set `PoolSolutions` and the desired `PoolSearchMode` before solving. Iterate over `range(model.SolCount)` via `SolutionNumber`. Read `PoolNX` and `PoolNObjVal` on Gurobi 13. Compare distinct business decisions when auxiliary values differ.
- **Scenarios**. Set `NumScenarios`, select each `ScenarioNumber`, and modify `ScenNObj`, `ScenNLB`, `ScenNUB`, or `ScenNRHS`. Check each scenario's available objective and bound before reading `ScenNX`. Use separate models for different structural decisions.
- **Batch work**. Give each run a stable instance ID, record its data version and parameters, and collect status independently. A remote batch submission also requires the appropriate server configuration.

See [callback contexts](callbacks.md) for event-specific queries and [multiple objectives](multi-objective.md) for separate optimization passes.
