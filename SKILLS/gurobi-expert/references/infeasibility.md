# Diagnosing infeasible and unbounded models

## Identify the solver's conclusion

- `INFEASIBLE` means no solution satisfies all constraints and bounds within the solver's criteria.
- `INF_OR_UNBD` requires another solve to distinguish the two outcomes.
- `UNBOUNDED` identifies an improving direction. To test feasibility separately, solve a copy with a zero objective.
- A limit with `SolCount == 0` leaves feasibility unresolved unless the status establishes more.

Preserve a baseline and diagnose a copy. Copying a model may omit pending changes, so update it first.

```python
from gurobipy import GRB

model.update()
with model.copy() as probe:
    probe.optimize()
    if probe.Status == GRB.INF_OR_UNBD:
        probe.Params.DualReductions = 0
        probe.reset()
        probe.optimize()
    if probe.Status == GRB.INFEASIBLE:
        probe.computeIIS()
        print([c.ConstrName for c in probe.getConstrs() if c.IISConstr])
        print([(v.VarName, v.IISLB, v.IISUB) for v in probe.getVars()
               if v.IISLB or v.IISUB])
        probe.write("conflict.ilp")
```

## Interpret an IIS

An irreducible inconsistent subsystem identifies a conflict. More than one conflict may exist. Check `IISMinimal` if computation was interrupted. Inspect variable bounds as well as named rows, quadratic constraints, general constraints, and SOS membership when present.

Trace each member to its source. Typical causes include an unintended nonnegative bound, a demand with no eligible supplier, or a mismatch between initial inventory and the first balance equation. Correct the input or rule, then solve again.

## Quantify possible repairs

Use `feasRelax` on a fresh copy to specify exactly which bounds and rows may move and the penalty for each. For a quick diagnostic, `probe.feasRelaxS(0, False, False, True)` minimizes total linear constraint relaxation while keeping bounds fixed. Optimize the modified copy. Separate the relaxation cost from the business objective and report changes in original units.

For a continuous linear model, setting `InfUnbdInfo = 1` before solving can make a Farkas certificate or an unbounded ray available with an appropriate solution method. Look for missing caps, sign errors, and unrestricted variables in improving directions. Do not apply LP certificate attributes to a general MIP.
