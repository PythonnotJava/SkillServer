"""Capacitated vehicle routing with load propagation or lazy subtour constraints."""

import gurobipy as gp
from gurobipy import GRB
import math


def solve_cvrp_mtz(coords, demand, capacity, depot_id=0):
    """Propagate vehicle loads along selected arcs to eliminate customer cycles."""
    V = list(coords.keys())
    C = [v for v in V if v != depot_id]

    dist = {}
    for i in V:
        for j in V:
            if i != j:
                dist[i, j] = math.hypot(
                    coords[i][0] - coords[j][0], coords[i][1] - coords[j][1]
                )

    A = list(dist.keys())

    with gp.Env() as env, gp.Model(env=env, name="cvrp_mtz") as m:
        m.Params.TimeLimit = 300

        x = m.addVars(A, vtype=GRB.BINARY, name="x")
        u = m.addVars(V, lb=0, ub=capacity, name="u")

        m.setObjective(gp.quicksum(dist[i, j] * x[i, j] for (i, j) in A), GRB.MINIMIZE)

        for i in C:
            m.addConstr(gp.quicksum(x[i, j] for j in V if j != i) == 1, name=f"out_{i}")
            m.addConstr(gp.quicksum(x[j, i] for j in V if j != i) == 1, name=f"in_{i}")

        for i, j in A:
            if i in C and j in C:
                m.addConstr(
                    u[i] + demand[j] - u[j] <= capacity * (1 - x[i, j]),
                    name=f"mtz_{i}_{j}",
                )

        m.addConstr(u[depot_id] == 0)
        for i in C:
            m.addConstr(u[i] >= demand[i])

        m.optimize()

        if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) and m.SolCount > 0:
            print(f"\nTotal cost: {m.ObjVal:.2f}")
            used = [(i, j) for (i, j) in A if x[i, j].X > 0.5]
            _print_routes(used, depot_id)
            return m.ObjVal, used
        else:
            print(f"No solution status={m.Status}")
            return None, None


def _print_routes(edges, depot):
    starts = [j for (i, j) in edges if i == depot]
    for start in starts:
        route = [depot, start]
        cur = start
        while cur != depot:
            nxt_list = [j for (i, j) in edges if i == cur]
            if not nxt_list:
                break
            cur = nxt_list[0]
            route.append(cur)
        print(f"  Route: {' -> '.join(map(str, route))}")


def solve_cvrp_dfj(coords, demand, capacity, K, depot_id=0):
    """Reject disconnected routes in an incumbent callback."""
    V = list(coords.keys())
    C = [v for v in V if v != depot_id]

    dist = {}
    for i in V:
        for j in V:
            if i != j:
                dist[i, j] = math.hypot(
                    coords[i][0] - coords[j][0], coords[i][1] - coords[j][1]
                )
    A = list(dist.keys())

    m = gp.Model("cvrp_dfj")
    x = m.addVars(range(K), A, vtype=GRB.BINARY, name="x")

    m.setObjective(
        gp.quicksum(dist[i, j] * x[k, i, j] for k in range(K) for (i, j) in A),
        GRB.MINIMIZE,
    )

    for i in C:
        m.addConstr(gp.quicksum(x[k, i, j] for k in range(K) for j in V if j != i) == 1)
    for k in range(K):
        m.addConstr(
            gp.quicksum(demand[i] * x[k, i, j] for i in C for j in V if j != i)
            <= capacity
        )
    for k in range(K):
        for i in C:
            m.addConstr(
                gp.quicksum(x[k, i, j] for j in V if j != i)
                == gp.quicksum(x[k, j, i] for j in V if j != i)
            )
        m.addConstr(gp.quicksum(x[k, depot_id, j] for j in C) <= 1)

    def subtours(k, sol):
        # A chain that reaches the depot is a legitimate part of a route.
        successor = {i: j for i, j in A if i != depot_id and sol[k, i, j] > 0.5}
        while successor:
            current = next(iter(successor))
            path = []
            while current in successor:
                path.append(current)
                current = successor.pop(current)
            if current in path:
                yield path[path.index(current) :]

    def cb(model, where):
        if where == GRB.Callback.MIPSOL:
            sol = model.cbGetSolution(model._x)
            for k in range(K):
                for S in subtours(k, sol):
                    model.cbLazy(
                        gp.quicksum(model._x[k, i, j] for i in S for j in S if i != j)
                        <= len(S) - 1
                    )

    m._x = x
    m.Params.LazyConstraints = 1
    m.Params.TimeLimit = 300
    m.optimize(cb)
    return m


if __name__ == "__main__":
    coords = {
        0: (50, 50),  # depot
        1: (10, 20),
        2: (90, 30),
        3: (40, 80),
        4: (80, 90),
        5: (20, 60),
        6: (60, 10),
    }
    demand = {0: 0, 1: 15, 2: 20, 3: 10, 4: 25, 5: 18, 6: 12}
    capacity = 50
    solve_cvrp_mtz(coords, demand, capacity)
