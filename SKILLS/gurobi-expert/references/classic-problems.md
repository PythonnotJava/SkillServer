# Classic optimization problems

Choose the formulation by decision and feasible set. The same data can lead to different models depending on whether assignments are exclusive, demand can be split, or resources can be shared.

| Problem | Decision | Core constraints | Check |
| --- | --- | --- | --- |
| Assignment | Binary worker–job pairs | Cover each job once and respect each worker's capacity | Missing eligibility arcs can make full coverage impossible. |
| Knapsack | Binary item selections | Sum of chosen weights cannot exceed capacity | Compare value and weight against a hand-built subset. |
| Facility location | Open flags and shipments | Meet demand and link each facility's output to its open capacity | Count fixed charges once per site. |
| Traveling salesman | Selected edges | Degree two and a single connected tour for a symmetric instance | Check connectivity independently. |
| Workforce scheduling | Worker–shift assignments | Availability, coverage, rest, and workload limits | Identify exactly which shortages are allowed. |
| Multi-commodity flow | Quantity per product and arc | Balance each product separately and share capacity across products | Reconcile total supply and demand per product. |
| Mean–variance portfolio | Asset weights | Budget, return target, exposure limits | Verify the covariance matrix order and units. |
| Vehicle routing | Depot tours | Customer visits, load limits, and optional time windows | Recompute the load and visit time of every route. |
| N queens | Binary board cells | One queen per row and column and at most one per diagonal | Check both diagonal directions. |
| Lot sizing | Production, setup flags, inventory | Material balance, fixed costs, and terminal inventory | Enforce the intended initial and terminal states. |

## Assignment and covering

```python
choose = model.addVars(eligible_pairs, vtype=GRB.BINARY, name="assign")
model.addConstrs((choose.sum("*", j) == 1 for j in jobs), name="cover")
model.addConstrs((choose.sum(i, "*") <= 1 for i in workers), name="load")
model.setObjective(choose.prod(cost), GRB.MINIMIZE)
```

Use a coverage lower bound instead of equality if multiple eligible workers can satisfy a shift. For candidate shift patterns, a set-partitioning variable may represent an entire feasible assignment.

## Shared transport capacity

For each commodity and node, set outgoing flow minus incoming flow equal to net supply. Each edge also needs a separate capacity constraint shared by all commodities.

```python
flow = model.addVars(products, arcs, name="flow")
for i, j in arcs:
    model.addConstr(flow.sum("*", i, j) <= capacity[i, j])
for product in products:
    for node in nodes:
        model.addConstr(flow.sum(product, node, "*") - flow.sum(product, "*", node)
                        == supply[product, node])
```

## Choose a complete example

See the [knapsack](../assets/templates/mip_template.py), [facility location](python-api.md), [TSP](../assets/templates/tsp_template.py), [shift coverage](../assets/templates/multiobj_template.py), [portfolio](../assets/templates/qp_template.py), [matrix and queens](../assets/templates/matrix_template.py), and [production planning](../assets/templates/production_planning_template.py) examples. For delivery fleets, choose a [routing formulation](vrp-complete.md).
