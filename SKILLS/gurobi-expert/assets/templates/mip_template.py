"""Build and solve a binary selection problem and handle solver status."""

import gurobipy as gp
from gurobipy import GRB


def build_and_solve():
    items = ["A", "B", "C", "D"]
    profit = {"A": 3, "B": 5, "C": 4, "D": 6}
    weight = {"A": 2, "B": 3, "C": 4, "D": 5}
    capacity = 8

    with gp.Env() as env, gp.Model(env=env, name="mip") as m:
        m.Params.TimeLimit = 300
        m.Params.MIPGap = 0.01
        m.Params.Threads = 0
        # m.Params.LogFile = "solve.log"

        x = m.addVars(items, vtype=GRB.BINARY, name="x")

        m.addConstr(
            gp.quicksum(weight[i] * x[i] for i in items) <= capacity, name="capacity"
        )

        m.setObjective(gp.quicksum(profit[i] * x[i] for i in items), GRB.MAXIMIZE)

        m.optimize()

        if m.Status == GRB.OPTIMAL:
            print(f"Optimal objective: {m.ObjVal}")
            for i in items:
                if x[i].X > 0.5:
                    print(f"  Select {i}")
        elif m.Status == GRB.TIME_LIMIT and m.SolCount:
            print(f"Time limit. Incumbent objective: {m.ObjVal}, gap: {m.MIPGap:.2%}")
        elif m.Status == GRB.INFEASIBLE:
            print("Infeasible model. Computing an IIS...")
            m.computeIIS()
            m.write("infeas.ilp")
        elif m.Status == GRB.UNBOUNDED:
            print("Unbounded model")
        else:
            print(f"Status: {m.Status}")


if __name__ == "__main__":
    build_and_solve()
