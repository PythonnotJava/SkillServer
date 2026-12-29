# Numerical diagnostics

## Read the log before changing parameters

Record the ranges for matrix coefficients, bounds, objective coefficients, and right-hand sides. A wide range is a reason to inspect units and row construction. It does not prove that a result is wrong. Start with `model.printStats()`. After a solution is available, use `model.printQuality()`.

| Observation | What to inspect | First change to test |
| --- | --- | --- |
| Very large matrix entries | Big M values and unit conversions | Derive bounds per row or use indicators |
| Nearly zero coefficients | Rounding, chained division, mixed units | Rebuild source data in consistent units |
| Unexpected flow through a closed facility | A large capacity multiplied by a near-zero binary | Tighten capacity and check original residuals |
| Conflicting statuses under different methods | Near-dependent rows, missing bounds, inconsistent scaling | Export a reproducible model and compare logs |
| Large objective with tiny differences | Penalty weights and priority scales | Separate priorities or normalize components |

## Choose useful units

Replace grams with kilograms or currency units with thousands when this reduces scale differences. If `x = 1000 y`, transform bounds, constraints, and the objective consistently. Preserve the conversion in the reporting layer. Rounding input data can change the feasible set.

For an LP with a suitable basis, inspect `Kappa` or `KappaExact`. A high condition number means small perturbations can have large effects. Check for nearly parallel constraints and repeated conversions.

## Locate extreme coefficients

```python
model.update()
entries = []
for row in model.getConstrs():
    expr = model.getRow(row)
    for i in range(expr.size()):
        value = expr.getCoeff(i)
        if value:
            entries.append((abs(value), row.ConstrName, expr.getVar(i).VarName))
if entries:
    print("Smallest", min(entries))
    print("Largest", max(entries))
```

This scans linear rows only. Inspect quadratic and nonlinear expressions separately. The [diagnostic script](../assets/scripts/gurobi_diagnostic.py) also displays ranges and quality information.

## Run controlled experiments

Keep a baseline. Try `NumericFocus` levels 1 through 3 separately if numerical warnings persist. Compare status, objective, original-unit violations, and runtime. Tighter `FeasibilityTol` or `IntFeasTol` can help identify borderline cases, but cannot supply missing data precision or improve a weak formulation.
