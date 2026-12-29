# Starting a gurobipy model

Use the Python interpreter that runs the project. Check the package and license separately. A successful import proves the package is available, while creating an environment exercises license discovery.

```sh
python -m pip show gurobipy
python -c "import gurobipy as gp; print(gp.gurobi.version())"
```

Install `gurobipy` in the intended environment if needed. Keep license files and credentials outside examples and issue reports.

## Facility location example

```python
import gurobipy as gp
from gurobipy import GRB

fixed = {"east": 60, "west": 45}
capacity = {"east": 8, "west": 6}
orders = {"A": 4, "B": 3}
cost = {("east", "A"): 2, ("east", "B"): 5,
        ("west", "A"): 6, ("west", "B"): 1}

with gp.Model("locations") as model:
    opened = model.addVars(list(fixed), vtype=GRB.BINARY, name="open")
    ship = model.addVars(list(cost), name="ship")
    model.addConstrs((ship.sum(i, "*") <= capacity[i] * opened[i]
                      for i in fixed), name="limit")
    model.addConstrs((ship.sum("*", j) == orders[j]
                      for j in orders), name="serve")
    model.setObjective(opened.prod(fixed) + ship.prod(cost), GRB.MINIMIZE)
    model.Params.TimeLimit = 60
    model.optimize()

    print("Status", model.Status)
    if model.SolCount:
        print("Objective", model.ObjVal)
        print("Facilities", [i for i in fixed if opened[i].X > 0.5])
        print("Shipments", {a: v.X for a, v in ship.items() if v.X > 1e-6})
```

The east facility alone can serve both orders at cost 83. The west facility alone lacks capacity. This is a useful baseline when changing costs or adding requirements.

## Select an expression type

Use `addVar` for a scalar, `addVars` for indexed variables, and `addMVar` for a dense decision array. A `tupledict` lets you sum sparse keys without generating unwanted combinations. `gp.quicksum` works well for long sums. Large linear rows can also use `gp.LinExpr(coefficients, variables)`.

Build comparisons symbolically with `<=`, `==`, or `>=`. A Python `if` statement cannot branch on an unsolved decision. Use an indicator or another explicit mathematical relation.

## Update, save, and debug

Many edits are queued until `update()`, `optimize()`, or `write()`. Update before inspecting counts or copying an incomplete model. Use `model.write("debug.lp")` for readable equations and `model.write("debug.mps")` for interchange. A model export can contain confidential data.

Read back a saved model with `gp.read(path)`. Check data dimensions, status, and available solutions before querying attributes. For larger examples, see the [advanced API guide](python-api-deep.md), [callbacks](callbacks.md), and [parameter selection](parameters.md).
