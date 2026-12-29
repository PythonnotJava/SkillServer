# Callbacks, lazy constraints, and cuts

Register a callable with `model.optimize(callback)`. Gurobi supplies the model and a `where` value. Query only information that belongs to that event.

| Event under `GRB.Callback` | Useful data and actions |
| --- | --- |
| `PRESOLVE` | Inspect removed rows or columns with `PRE_ROWDEL` and `PRE_COLDEL`. |
| `SIMPLEX` | Read `SPX_ITRCNT` and `SPX_OBJVAL`. |
| `MIP` | Read `MIP_OBJBST`, `MIP_OBJBND`, `MIP_SOLCNT` and `MIP_NODCNT`. |
| `MIPSOL` | Retrieve a proposed integer solution with `cbGetSolution` and check omitted feasibility requirements. |
| `MIPNODE` | Check `MIPNODE_STATUS` before retrieving a relaxation with `cbGetNodeRel`. |
| `BARRIER` | Monitor primal and dual objective values and residuals. |
| `MESSAGE` | Capture `MSG_STRING` when a complete solver log is necessary. |

## Enforce missing requirements

Set `LazyConstraints = 1` before optimization. At `MIPSOL`, identify a violated condition and call `cbLazy`. Recheck every candidate, including solutions generated away from ordinary branch-and-bound nodes.

```python
def check_pairs(model, where):
    if where != GRB.Callback.MIPSOL:
        return
    values = model.cbGetSolution(model._selected)
    for a, b in model._conflicts:
        if values[a] + values[b] > 1.5:
            model.cbLazy(model._selected[a] + model._selected[b] <= 1)

model._selected = selected
model._conflicts = forbidden_pairs
model.Params.LazyConstraints = 1
model.optimize(check_pairs)
```

For a small known list of incompatible pairs, add the rows up front. Use separation when the full family is too large to enumerate. The [TSP example](../assets/templates/tsp_template.py) separates disconnected cycles.

## Strengthen a relaxation

A user cut must preserve all feasible integer solutions. At `MIPNODE`, require an optimal node relaxation, identify a violated valid inequality, and add it through `cbCut`. Consider `PreCrush = 1` when presolve may prevent a cut from mapping to the transformed model.

Use `cbSetSolution` to propose heuristic values. Let the solver check feasibility. An attempted injection is not evidence of acceptance.

## Monitor and stop

In a `MIP` callback, first check `MIP_SOLCNT`. For a business tolerance `delta` in currency units, stop with `model.terminate()` when `abs(best - bound) <= delta`. Prefer `MIPGapAbs` if this is the only criterion. Distinguish termination from a proof of optimality.

Keep callback state on the model or in a per-run object. Avoid network operations and frequent disk writes in the hot path. If separation fails, capture the exception and stop the solve so the host can reject an unchecked result. See the [monitoring template](../assets/templates/callback_template.py).
