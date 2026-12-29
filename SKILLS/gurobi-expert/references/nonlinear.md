# Nonlinear models in gurobipy

## Choose the expression type

Keep affine and quadratic structure explicit where possible. For a general nonlinear function, introduce a result variable, equate it to the expression, and express limits through the variable's bounds. The same approach lets a nonlinear quantity participate in a linear objective.

```python
import gurobipy as gp
from gurobipy import GRB, nlfunc

with gp.Model("bounded_growth") as model:
    x = model.addVar(lb=0, ub=3, name="x")
    growth = model.addVar(lb=1, ub=4, name="growth")
    model.addConstr(growth == nlfunc.exp(x))
    model.setObjective(x, GRB.MAXIMIZE)
    model.optimize()
    if model.SolCount:
        print(x.X, growth.X)
```

Here the independent check is `x <= log(4)`. A bound on `growth` expresses the inequality while keeping the nonlinear expression in a result equation.

## Check domains and bounds

- Give a logarithm a strictly positive argument and a square root a nonnegative one.
- Keep denominators separated from zero. When the denominator can change sign, account for both regions before multiplying an inequality.
- Use meaningful finite bounds for each factor of a product. Check signs and domains for fractional powers.
- For regression, bind each residual to a signed variable and minimize the sum of squared residuals. Recompute every residual from the fitted parameters.

## Global and local targets

A global solve can require spatial branching. A local solution can be useful for a continuous nonconvex problem when the user accepts a local target. On Gurobi 13, `OptimalityTarget = 1` requests that local approach for eligible models. Inspect the resulting status, including `LOCALLY_OPTIMAL`, and label it accurately. Check several starting points where local sensitivity matters.

## Piecewise approximations

Use `addGenConstrPWL(x, y, xpts, ypts)` with breakpoints in domain order when the business rule is piecewise linear or an approximation is acceptable. Document the approximation interval and evaluate errors between breakpoints. A good fit at the breakpoints alone says little about the largest error.

The [nonlinear template](../assets/templates/nlp_template.py) includes regression, bounded expressions, and a barrier example. See [Gurobi nonlinear functions](https://docs.gurobi.com/projects/optimizer/en/current/features/nonlinear.html) for supported operators and solver behavior.
