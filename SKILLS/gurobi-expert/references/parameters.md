# Choosing and evaluating solver parameters

Start with the defaults. Record solver version, hardware, model fingerprint, input data, status, objective, best bound, gap, and runtime. Change one assumption or parameter group at a time.

## Set controls

```python
model.Params.TimeLimit = 120
model.setParam("MIPGap", 0.01)
model.Params.LogFile = "baseline.log"
model.write("baseline.prm")
model.optimize()
```

`TimeLimit` is measured in seconds. `MIPGap` is a fraction. For objectives near zero or crossing zero, consider an absolute gap in business units. A time limit does not guarantee a feasible solution. Check `SolCount`.

## Match the control to the symptom

| Symptom | Candidate experiment | What to compare |
| --- | --- | --- |
| No incumbent | Supply a partial start, test `MIPFocus = 1`, or vary `Heuristics` | Time and objective of first feasible solution |
| Incumbent good, proof slow | Try `MIPFocus = 2` | Remaining gap at equal work |
| Weak bound | Strengthen variable bounds and linking constraints, then try `MIPFocus = 3` | Root bound and bound improvement |
| Large tree | Compare `Cuts` and `Presolve` settings | Node count, time per node, total work |
| Memory pressure | Reduce `Threads` or configure `NodefileStart` and `NodefileDir` | Peak memory, disk activity, elapsed time |
| Expensive root relaxation | Compare eligible `Method` values, consider `NoRelHeurWork` for early incumbents | Time to first solution and root progress |
| Numerical warnings | Audit units before testing `NumericFocus` | Original-unit residuals and stability |
| Repeated experiments | Fix the instance and `Seed`, use `WorkLimit` where appropriate | Distribution of results across representative cases |

`FeasibilityTol`, `IntFeasTol`, and `OptimalityTol` affect acceptance criteria. Use them deliberately. `NonConvex` controls treatment of nonconvex quadratic structure. Inspect that structure before changing the setting.

## Tune and validate

```python
model.Params.TuneTimeLimit = 300
model.tune()
for index in range(model.TuneResultCount):
    model.getTuneResult(index)
    model.write(f"candidate-{index}.prm")
```

Tune a representative model and validate candidates on held-out cases. Restore defaults with `resetParams()` or start fresh, load the chosen parameter file with `read()`, and reapply common limits. Save the winning configuration and the baseline data together. Only parameters documented as callback-settable can be changed through `cbSetParam` during a solve.
