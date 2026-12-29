# Reading model and solution attributes

An attribute describes a model object or result. A parameter controls the next solve. Update pending edits before querying model structure.

| Object | Useful attributes | Availability |
| --- | --- | --- |
| Model size | `NumVars`, `NumConstrs`, `NumQConstrs`, `NumGenConstrs`, `NumNZs` | After model construction and update |
| Model type | `IsMIP`, `IsQP`, `IsQCP`, `IsMultiObj` | After update |
| Optimization | `Status`, `Runtime`, `Work`, `IterCount`, `NodeCount` | Inspect after an optimization attempt |
| Objective | `ObjVal`, `ObjBound`, `MIPGap` | Objective requires a solution. Bounds and gaps depend on model and termination. |
| Variable definition | `VarName`, `LB`, `UB`, `VType`, `Obj` | The linear objective coefficient does not include quadratic terms. |
| Variable results | `X`, `RC`, `VBasis` | Reduced cost and basis attributes require a suitable continuous solution. |
| Linear row | `ConstrName`, `Sense`, `RHS`, `Slack`, `Pi`, `CBasis` | Duals and bases depend on the solve method and model class. |
| Quadratic row | `QCName`, `QCRHS`, `QCSlack`, `QCPi` | For eligible convex QCP duals, enable `QCPDual` before solving. |
| Quality | `MaxVio`, `BoundVio`, `ConstrVio`, `IntVio` | Use only with an available solution and appropriate model type. |

## Retrieve results together

```python
if model.SolCount:
    variables = model.getVars()
    values = model.getAttr("X", variables)
    for var, value in zip(variables, values):
        if abs(value) > 1e-7:
            print(var.VarName, value)
    model.printQuality()
```

When multiple solutions were retained, select a solution with `model.Params.SolutionNumber`. In Gurobi 13 read `PoolNObjVal` and `PoolNX` for that selection. `X` continues to represent the incumbent.

For a continuous LP, `Pi` and `RC` describe marginal changes under the current assumptions. If you fix integer decisions and solve the resulting LP, label dual values as conditional on those fixed decisions.

After computing an IIS, inspect `IISConstr`, `IISLB`, `IISUB`, `IISQConstr` and `IISGenConstr` as applicable. An unavailable attribute is distinct from a measured value of zero.
