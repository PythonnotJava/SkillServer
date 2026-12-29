# Vehicle routing with capacities and service windows

## Pick the index set

Use directed arcs `(i, j)` for a homogeneous fleet when the identity of a vehicle does not matter. Add a vehicle index `k` when capacities, depots, costs, availability, or customer eligibility depend on the vehicle. Exclude self-loops and provably infeasible arcs.

| Variant | Additional decision or restriction |
| --- | --- |
| CVRP | Limit the demand on each route. |
| MDVRP | Select a depot and enforce the required return policy. |
| VRPTW | Track service start times, travel, waiting, and service duration. |
| Heterogeneous fleet | Associate capacity and fixed cost with each vehicle or class. |
| Multi-trip routing | Assign trips to vehicles and schedule depot turnaround between trips. |
| Pickup and delivery | Keep paired visits on the same vehicle and enforce precedence and onboard load. |

## Two-index capacitated model

For depot `0`, customers `C`, and capacity `Q`, let `x[i,j]` select an arc. Minimize total selected travel cost and add fixed departure costs if appropriate. Each customer needs exactly one arrival and one departure. Restrict departures from the depot if at most `K` vehicles are available.

For positive delivery demands, use cumulative delivered load `u[i]`.

```text
demand[i] <= u[i] <= Q
u[j] >= u[i] + demand[j] - Q * (1 - x[i,j])    for distinct customers i and j
```

These inequalities exclude customer-only cycles with positive demand. A zero-demand cycle can survive. Use a separate connectivity condition in that case. Keep depot returns outside the load propagation equations.

## Three-index and route-based models

For each vehicle, conserve flow at every customer, allow at most one departure, balance returns, and bound the sum of served demands. Require one visit per customer across the entire fleet.

For a disconnected directed customer cycle `S` on vehicle `k`, limit the number of selected arcs with both ends in `S` to `len(S) - 1`. Separate cycles at integer candidates using `cbGetSolution` and `cbLazy`. A chain that reaches the depot belongs to a route. See the [MTZ and lazy-cut examples](../assets/templates/cvrp_template.py).

Alternatively, precompute feasible routes and choose a minimum-cost set covering each customer exactly once. For large sets, a pricing problem may generate promising columns.

## Time windows

Use a service-start variable `t[i]`. If `i → j` is selected, enforce

```python
model.addConstr((x[i, j] == 1) >> (t[j] >= t[i] + service[i] + travel[i, j]))
```

Waiting is allowed by the inequality. Apply the recurrence to customers. For a return arc, check arrival against the depot closing time with a separate return variable or conditional upper bound.

- **Hard windows** require `earliest[i] <= t[i] <= latest[i]`. A customer whose latest service precedes the shortest possible travel time from the depot is unreachable.
- **Soft windows** introduce nonnegative early and late deviations bounded below by `earliest[i] - t[i]` and `t[i] - latest[i]`. Add separate penalties in the objective. Keep genuinely hard operating limits explicit.
- **Multiple depots** require a depot assignment or vehicle-specific start and end node for closed routes. Simple depot flow balance permits cross-depot returns.

## Validate the route output

Trace every departure until it reaches a depot. Each customer should appear exactly once. Recompute travel cost, load, service times, waiting, window violations, and return arrival. Compare hard and soft schedules from the [time-window example](../assets/templates/vrptw_template.py). Use symmetry breaking only for vehicles that can actually be exchanged.
