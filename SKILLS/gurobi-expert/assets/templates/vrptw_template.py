"""Vehicle routes with capacity limits and hard or soft service windows."""

import gurobipy as gp
from gurobipy import GRB
import math


def solve_vrptw(
    coords,
    demand,
    tw_lb,
    tw_ub,
    service_time,
    capacity,
    depot_id=0,
    mode="hard",
    early_penalty=10.0,
    late_penalty=10.0,
    time_limit=300,
):
    """Use hard service windows or penalize early and late visits in soft mode."""
    V = list(coords.keys())
    C = [v for v in V if v != depot_id]

    T_ij = {}
    dist = {}
    for i in V:
        for j in V:
            if i != j:
                d = math.hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1])
                dist[i, j] = d
                T_ij[i, j] = d
    A = list(dist.keys())

    with gp.Env() as env, gp.Model(env=env, name=f"vrptw_{mode}") as m:
        m.Params.TimeLimit = time_limit

        x = m.addVars(A, vtype=GRB.BINARY, name="x")
        t = m.addVars(V, lb=0, name="t")
        u = m.addVars(V, lb=0, ub=capacity, name="u")

        if mode == "soft":
            early = m.addVars(C, lb=0, name="early")  # max(0, a_i - t_i)
            late = m.addVars(C, lb=0, name="late")  # max(0, t_i - b_i)

        obj_dist = gp.quicksum(dist[i, j] * x[i, j] for (i, j) in A)
        if mode == "soft":
            obj_tw = early_penalty * gp.quicksum(
                early[i] for i in C
            ) + late_penalty * gp.quicksum(late[i] for i in C)
            m.setObjective(obj_dist + obj_tw, GRB.MINIMIZE)
        else:
            m.setObjective(obj_dist, GRB.MINIMIZE)

        for i in C:
            m.addConstr(gp.quicksum(x[i, j] for j in V if j != i) == 1)
            m.addConstr(gp.quicksum(x[j, i] for j in V if j != i) == 1)

        for i, j in A:
            if i in C and j in C:
                m.addConstr(u[i] + demand[j] - u[j] <= capacity * (1 - x[i, j]))
        m.addConstr(u[depot_id] == 0)
        for i in C:
            m.addConstr(u[i] >= demand[i])

        # Departures and returns share a depot ID, but not a time variable.
        m.addConstr(t[depot_id] == tw_lb.get(depot_id, 0))
        for i, j in A:
            arrival = t[i] + service_time.get(i, 0) + T_ij[i, j]
            if j != depot_id:
                m.addConstr((x[i, j] == 1) >> (arrival <= t[j]), name=f"time_{i}_{j}")
            elif depot_id in tw_ub:
                m.addConstr(
                    (x[i, j] == 1) >> (arrival <= tw_ub[depot_id]), name=f"return_{i}"
                )

        if mode == "hard":
            for i in V:
                m.addConstr(t[i] >= tw_lb.get(i, 0))
                m.addConstr(t[i] <= tw_ub.get(i, 10**9))
        else:  # soft
            for i in C:
                m.addConstr(early[i] >= tw_lb[i] - t[i])
                m.addConstr(late[i] >= t[i] - tw_ub[i])

        m.optimize()

        if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) and m.SolCount > 0:
            print(f"\nTotal cost: {m.ObjVal:.2f}")
            print("Routes with service start times")
            used = [(i, j) for (i, j) in A if x[i, j].X > 0.5]
            starts = [j for (i, j) in used if i == depot_id]
            for start in starts:
                cur = start
                route = [(depot_id, t[depot_id].X)]
                while cur != depot_id:
                    route.append((cur, t[cur].X))
                    nxt = [j for (i, j) in used if i == cur]
                    if not nxt:
                        break
                    cur = nxt[0]
                route.append((depot_id, None))
                print(
                    "  "
                    + " -> ".join(
                        f"{n}({tt:.1f})" if tt is not None else f"{n}"
                        for n, tt in route
                    )
                )

            if mode == "soft":
                total_early = sum(early[i].X for i in C)
                total_late = sum(late[i].X for i in C)
                print(
                    f"Total earliness: {total_early:.1f}, Total lateness: {total_late:.1f}"
                )
            return m.ObjVal, used


if __name__ == "__main__":
    coords = {
        0: (50, 50),  # depot
        1: (10, 20),
        2: (90, 30),
        3: (40, 80),
        4: (80, 90),
        5: (20, 60),
    }
    demand = {0: 0, 1: 10, 2: 20, 3: 15, 4: 12, 5: 18}
    tw_lb = {0: 0, 1: 10, 2: 30, 3: 50, 4: 70, 5: 40}
    tw_ub = {0: 200, 1: 65, 2: 60, 3: 90, 4: 110, 5: 80}
    service = {0: 0, 1: 5, 2: 8, 3: 6, 4: 5, 5: 7}

    print("=== Hard time windows ===")
    solve_vrptw(coords, demand, tw_lb, tw_ub, service, capacity=40, mode="hard")

    print("\n=== Soft time windows ===")
    solve_vrptw(
        coords,
        demand,
        tw_lb,
        tw_ub,
        service,
        capacity=40,
        mode="soft",
        early_penalty=5,
        late_penalty=15,
    )
