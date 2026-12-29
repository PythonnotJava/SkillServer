---
name: gurobi-expert
description: Formulate, implement, and diagnose optimization models with Gurobi and gurobipy. Use for linear, mixed-integer, quadratic, nonlinear, multi-objective, scheduling, and vehicle routing problems.
---

# Gurobi modeling and diagnostics

Start with the decision the model must support. Identify units, indices, planning horizon, data sources, hard constraints, and acceptable trade-offs. If a model exists, preserve its variable meanings and reproduce the reported behavior before changing it.

## Formulate and solve

1. Define a variable for each independent decision. Record its domain, units, and finite bounds where known. Exclude impossible index combinations.
2. Write the objective and named constraints. Check that every term in a sum has compatible units. Distinguish mandatory constraints from preferences with penalties.
3. Choose the simplest formulation that represents the decision. Prefer a tight bound or indicator constraint over an arbitrary large constant. Document approximations.
4. Verify the installed solver version and license. Run a small, hand-checkable instance first. Inspect the log for model dimensions, coefficient ranges, presolve reductions, and warnings.
5. Read `Status` and `SolCount` before accessing a solution. Recalculate the objective and important constraints from the returned decisions. Report the incumbent, bound, gap, and termination reason where applicable.

## Find the right reference

| Question | Guide |
| --- | --- |
| How should I express the business rules? | [Model formulation](references/modeling.md), [modeling patterns](references/modeling-tricks.md), [worked cases](references/chinese-cases.md) |
| Which API should I use? | [Python API](references/python-api.md), [advanced Python](references/python-api-deep.md), [attributes](references/attributes.md), [quick reference](references/quick-reference.md) |
| What if the objectives compete or the equations are nonlinear? | [Multiple objectives](references/multi-objective.md), [nonlinear models](references/nonlinear.md), [version notes](references/new-features-13.md) |
| Why is the solve failing or slow? | [Infeasibility](references/infeasibility.md), [numerics](references/numerical-issues.md), [parameters](references/parameters.md), [callbacks](references/callbacks.md) |
| Is there an established formulation? | [Classic problems](references/classic-problems.md), [vehicle routing](references/vrp-complete.md) |

## Start from a template

Use the [model diagnostic](assets/scripts/gurobi_diagnostic.py) to inspect a saved model. Check template assumptions against the user's data.

- [LP](assets/templates/lp_template.py), [MIP](assets/templates/mip_template.py), [QP](assets/templates/qp_template.py), [nonlinear](assets/templates/nlp_template.py)
- [Matrix API](assets/templates/matrix_template.py), [callbacks](assets/templates/callback_template.py), [multiple objectives](assets/templates/multiobj_template.py)
- [Production planning](assets/templates/production_planning_template.py), [state and action](assets/templates/state_action_template.py)
- [TSP](assets/templates/tsp_template.py), [capacitated routing](assets/templates/cvrp_template.py), [time windows](assets/templates/vrptw_template.py)

If no feasible solution is available, explain what the solver established and what evidence to collect next. When execution is unavailable, distinguish a proposed formulation from a tested result.
