# Seven worked modeling cases

## 1. Six-month production planning

The [planning template](../assets/templates/production_planning_template.py) starts with 1,000 employees and 15,000 units of inventory. The six monthly demands are 20,000, 40,000, 42,000, 35,000, 19,000, and 18,500 units. Require at least 10,000 units at the end.

Let `x` be internal production, `y` outsourcing, `S` sales, `I` closing inventory, `P` headcount, and `O` overtime hours. For each month, enforce the following relationships.

```text
I[t] = I[t-1] + x[t] + y[t] - S[t]
P[t] = P[t-1] + hires[t] - departures[t]
5 x[t] <= 160 P[t] + O[t]
O[t] <= 20 P[t]
```

Distinguish unmet demand from backorders. A lost sale reduces this month's revenue. A backorder also changes next month's balance. Charge labor, materials, inventory, outsourcing, and staffing changes in compatible units. Recalculate net revenue from the final schedule.

## 2. Integer decisions with fractional expressions

For the equation `a/(b+c) + b/(a+c) + c/(a+b) = 4`, the positive-integer domain keeps denominators positive. A formulation with auxiliary ratios has continuous variables and product equalities. A numerical candidate can satisfy solver tolerances while failing exact equality. Validate any candidate independently.

```python
from fractions import Fraction

def valid(a, b, c):
    return min(a, b, c) > 0 and (
        Fraction(a, b + c) + Fraction(b, a + c) + Fraction(c, a + b) == 4
    )
```

Record finite search bounds. An infeasibility result on those bounds applies only to that search region.

## 3. Crew scheduling

Create one variable per feasible crew pairing, with a cost and a set of covered legs. Each flight leg must have the required coverage. Generate pairings that respect duty length, connections, qualifications, and rest. If a leg has no feasible pairing, report that before solving. A staffing model with individual employees may also need employee-specific assignment constraints.

## 4. Distribution network design

Choose open facilities and shipment quantities. Limit aggregate shipments by installed capacity times the open flag. Balance inbound and outbound quantities at intermediate nodes. For a single-source requirement, add binary customer assignments. Compare the result against a split-shipment baseline to quantify the cost of that restriction.

## 5. Sliding puzzle

Use `x[k,i,p]` for the position of tile `i` after step `k` and `y[k,i,p,q]` for a move along an adjacent edge. Fix the initial state at zero. Actions begin at step one. Require an empty destination, conserve tile positions, and permit at most one move per step.

The [state-action example](../assets/templates/state_action_template.py) uses a reachable three-move instance. Minimize the number of moves and place unused steps at the end. A horizon shorter than the required path can make a reachable target appear infeasible.

## 6. Dense storage retrieval

Compare an item-indexed formulation that tracks each package with an occupancy formulation that distinguishes target items from interchangeable blockers. Both require adjacent moves into free positions. Count handling operations separately from elapsed time when simultaneous moves are allowed. Validate a returned plan by replaying moves against the initial storage map.

## 7. Robot assembly planning

Index production by robot type and period. Link finished units to component stocks through a bill of materials, and limit assembly time by line capacity. Include setup decisions only when changing the product mix has a real cost or delay. Count components when they are consumed, account for any lead time, and verify that each shipment has a corresponding completed unit.

For all seven cases, check a small instance manually, compare a feasible baseline with the optimized plan, and report the decisions and assumptions alongside the objective.
