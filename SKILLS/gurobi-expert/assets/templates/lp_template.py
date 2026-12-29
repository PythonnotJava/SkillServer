"""Allocate production resources and inspect LP sensitivity information."""

import gurobipy as gp
from gurobipy import GRB


def solve_lp():
    products = ["P1", "P2", "P3"]
    resources = ["R1", "R2"]

    profit = {"P1": 20, "P2": 25, "P3": 30}
    usage = {
        ("P1", "R1"): 1,
        ("P1", "R2"): 2,
        ("P2", "R1"): 2,
        ("P2", "R2"): 3,
        ("P3", "R1"): 3,
        ("P3", "R2"): 1,
    }
    available = {"R1": 100, "R2": 80}

    with gp.Env() as env, gp.Model(env=env, name="lp") as m:
        x = m.addVars(products, lb=0, name="x")

        m.addConstrs(
            (
                gp.quicksum(usage[p, r] * x[p] for p in products) <= available[r]
                for r in resources
            ),
            name="resource",
        )

        m.setObjective(gp.quicksum(profit[p] * x[p] for p in products), GRB.MAXIMIZE)

        m.optimize()

        if m.Status == GRB.OPTIMAL:
            print(f"Maximum profit: {m.ObjVal:.2f}")
            for p in products:
                if x[p].X > 1e-6:
                    print(f"  {p}: {x[p].X:.2f} (Reduced cost RC={x[p].RC:.3f})")
            print("\nResource shadow prices")
            for c in m.getConstrs():
                print(f"  {c.ConstrName}: Pi={c.Pi:.3f}, Slack={c.Slack:.3f}")


if __name__ == "__main__":
    solve_lp()
