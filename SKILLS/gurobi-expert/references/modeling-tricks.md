# Formulation patterns

## Comparisons and implications

For integer expressions, replace `x > k` with `x >= k + 1` when `k` is integral. With real-valued data, define a meaningful separation in the original units. A strict inequality with no such margin has no exact closed linear representation.

For an integer expression `d`, encode `d != 0` with a binary choice between `d <= -1` and `d >= 1`. For a shortage flag, give the solver both directions when the business meaning is an equivalence.

```python
short = model.addVar(vtype=GRB.BINARY, name="short")
gap = model.addVar(lb=-capacity, ub=demand, vtype=GRB.INTEGER, name="gap")
model.addConstr(gap == demand - available)
model.addConstr((short == 1) >> (gap >= 1))
model.addConstr((short == 0) >> (gap <= 0))
```

An implication alone leaves the other branch free. Parenthesize both sides of `>>`.

## Calculate a specific big M

To enforce `a·x <= b` only when `z = 1`, use `a·x <= b + M(1-z)`. A valid bound over a box is

```text
M = max(0, sum(max(a[i] * lower[i], a[i] * upper[i]) for i in I) - b)
```

Compute this separately for each row. If the bound is infinite, derive missing limits, maximize the row's violation over a valid relaxation, or use an indicator. For an equality, upper and lower violations need separate bounds.

## Binary products and logic

For `w = z x` with binary `z` and `L <= x <= U`, impose all four inequalities.

```text
L z <= w <= U z
x - U(1-z) <= w <= x - L(1-z)
```

Give `w` bounds that include zero and every feasible active value. For two binary inputs, `w <= x`, `w <= z`, and `w >= x + z - 1` describe AND with a nonnegative result. For larger groups, use `gp.and_(*flags)` or `gp.or_(*flags)` with a binary result.

## Ratios, absolute values, and extrema

- With a strictly positive denominator, `a / b <= k` becomes `a <= k b` for constant `k`. A negative denominator reverses the inequality. A variable ratio `r` usually introduces a product `a = r b`. Exclude zero explicitly.
- For `t >= abs(x)` use `t >= x` and `t >= -x`. This only forces equality when the rest of the model favors smaller `t`. For exact equality set `model.addConstr(t == gp.abs_(x))`. Assign a compound argument to an auxiliary variable first.
- A lower envelope `t <= min(x, y)` needs two upper bounds. For exact extrema, use `gp.min_` or `gp.max_` in a result equation. Check both branches if the result affects feasibility.
- For integer demand `d` and positive integer pack size `k`, the ceiling count `n` satisfies `k(n-1)+1 <= d <= kn`. The floor count satisfies `kn <= d <= k(n+1)-1`. Add the two constraints separately in Python.

## Networks and scheduling

Write flow balance in a consistent direction, e.g. outflow minus inflow equals net supply. Check that net supply sums to zero. A degree constraint can admit a disconnected cycle. Use load or order propagation, or a [subtour callback](callbacks.md).

For travel from `i` to `j`, activate `start[j] >= start[i] + service[i] + travel[i,j]` on the chosen arc. Split start and return times at a depot. See the [routing guide](vrp-complete.md).

## Costs, coverage, and symmetry

A fixed charge uses `q <= capacity * open` and cost `fixed * open + unit * q`. If opening requires minimum production, include `q >= minimum * open`. For a continuous piecewise relationship, specify ordered breakpoints with `addGenConstrPWL`.

A set-partitioning model assigns one binary variable to each feasible pattern. For each item, require the sum over patterns containing it to equal one. Change equality to a lower bound for covering or an upper bound for packing.

For interchangeable machines, ordering their use flags can eliminate duplicate representations. First verify their costs, capacities, eligibility, and timing are identical.

## Verify equivalence

Enumerate tiny instances, including equality boundaries and negative values. Fix the original decisions and test whether auxiliary variables exist. Compare feasibility and objective values in both directions. Interpret binary solutions with a threshold and recheck the decoded decisions in original units.
