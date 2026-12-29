# Multiple objectives

Use a weighted blend when an explicit exchange rate between goals is meaningful. Use unequal priorities when a later goal may only improve within a defined loss on a higher-priority goal. The native multi-objective interface uses linear objectives and one overall optimization sense.

## Schedule coverage and wages

```python
model.ModelSense = GRB.MINIMIZE
model.setObjectiveN(uncovered.sum(), index=0, priority=10,
                    weight=1, abstol=0, reltol=0, name="shortfall")
model.setObjectiveN(wages, index=1, priority=1, weight=1, name="wages")
model.optimize()

if model.SolCount:
    for index in range(model.NumObj):
        model.Params.ObjNumber = index
        print(model.ObjNName, model.ObjNVal)
```

Larger priorities run first. Equal priorities are blended using their weights. Negate a component or its weight to maximize that component in an overall minimization. Keep weights comparable in scale.

## Choose tolerances deliberately

- For MIPs, the incumbent, bound, and gap criteria help determine the achievable base value. `ObjNAbsTol` and `ObjNRelTol` can permit additional degradation. A zero relative tolerance alone does not eliminate an absolute allowance.
- In hierarchical LPs, higher priorities are protected through reduced-cost fixing. `ObjNAbsTol` has a different interpretation, and `ObjNRelTol` is ignored. For a precise business cap, solve the first LP, add an explicit cap, and optimize the next objective.
- When goals have different units, report each component and the permitted loss separately. Test a case where the goals genuinely conflict.

Use `getMultiobjEnv(pass_index)` for parameters that apply to a particular pass. A pass may contain several objectives of equal priority. `ObjNumber` selects the objective for attribute queries. `SolutionNumber` selects a retained solution.

See the [workforce example](../assets/templates/multiobj_template.py) for a nonzero relative allowance and the [Gurobi multi-objective guide](https://docs.gurobi.com/projects/optimizer/en/current/features/multiobjective.html) for pass-specific rules.
