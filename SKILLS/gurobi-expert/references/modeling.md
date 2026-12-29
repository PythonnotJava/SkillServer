# From a decision to a Gurobi model

## Define the decisions

Write one sentence per variable family. For example, `ship[i,j]` is the number of tonnes sent from plant `i` to customer `j` during the week. Document the unit and the valid index set. Create only eligible combinations.

| Decision | Domain | Typical bound |
| --- | --- | --- |
| Quantity | Continuous | Physical or contractual capacity |
| Indivisible count | Integer | Available units |
| Selection | Binary | 0 or 1 |
| Signed deviation | Continuous | Negative and positive limits |
| Optional batch | Semi-continuous or semi-integer | Zero or an active production interval |

A new continuous variable defaults to a lower bound of zero. For a signed deviation, specify the negative lower bound explicitly. Named bounds often express restrictions more clearly than separate rows.

## Build indexed constraints

```python
import gurobipy as gp
from gurobipy import GRB

capacity = {"A": 8, "B": 6}
demand = {"X": 5, "Y": 7}
cost = {("A", "X"): 2, ("A", "Y"): 3, ("B", "Y"): 1}

with gp.Model("transport") as model:
    ship = model.addVars(list(cost), name="ship")
    model.addConstrs((ship.sum(i, "*") <= capacity[i] for i in capacity), name="supply")
    model.addConstrs((ship.sum("*", j) == demand[j] for j in demand), name="demand")
    model.setObjective(ship.prod(cost), GRB.MINIMIZE)
    model.optimize()
    if model.SolCount:
        print({arc: var.X for arc, var in ship.items() if var.X > 1e-6})
```

Check this instance by hand. Plant B serves six units at Y. Plant A serves five at X and one at Y. The cost is 19. Removing the A–Y arc makes the instance infeasible, even though total capacity still exceeds total demand.

## Choose an objective

Use one unit for the complete objective. If an unmet order is allowed, introduce an explicit shortage variable and document its penalty. If service must take precedence over cost, consider [prioritized objectives](multi-objective.md). Do not assign a large penalty to a hard constraint that must always hold.

## Check the model

- Test a zero-demand instance, a capacity bottleneck, and a knowingly impossible case.
- Inspect the generated LP file for missing index combinations, reversed inequalities, and accidental defaults.
- Recompute totals and residuals in business units. Compare a proposed reformulation on the same inputs and solver limits.
- Investigate numerical warnings before tightening tolerances. See [numerical diagnostics](numerical-issues.md).
