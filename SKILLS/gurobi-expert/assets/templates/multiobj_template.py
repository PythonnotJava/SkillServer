"""Workforce scheduling with prioritized objectives."""

import gurobipy as gp
from gurobipy import GRB


def multiobj_schedule():
    workers = ["Amy", "Bob", "Cat", "Dan", "Eve"]
    shifts = ["Mon", "Tue", "Wed", "Thu", "Fri"]

    wage = {"Amy": 10, "Bob": 12, "Cat": 11, "Dan": 13, "Eve": 9}
    demand = {"Mon": 3, "Tue": 2, "Wed": 4, "Thu": 3, "Fri": 2}

    unavail = {("Amy", "Wed"), ("Dan", "Fri"), ("Eve", "Mon")}

    with gp.Env() as env, gp.Model(env=env, name="multiobj") as m:
        x = m.addVars(workers, shifts, vtype=GRB.BINARY, name="x")

        for w, s in unavail:
            x[w, s].UB = 0

        slack = m.addVars(shifts, lb=0, name="slack")

        m.addConstrs(
            (x.sum("*", s) + slack[s] >= demand[s] for s in shifts), name="demand"
        )

        m.addConstrs((x.sum(w, "*") <= 4 for w in workers), name="maxshifts")

        m.ModelSense = GRB.MINIMIZE
        m.NumObj = 2

        m.setObjectiveN(
            slack.sum(),
            index=0,
            priority=10,
            weight=1.0,
            abstol=0,
            reltol=0.1,
            name="uncovered",
        )

        m.setObjectiveN(
            gp.quicksum(wage[w] * x[w, s] for w in workers for s in shifts),
            index=1,
            priority=1,
            weight=1.0,
            name="wage",
        )

        m.optimize()

        if m.Status == GRB.OPTIMAL:
            for i in range(m.NumObj):
                m.Params.ObjNumber = i
                print(f"Obj {i} ({m.getAttr('ObjNName')}): {m.ObjNVal:.2f}")

            print("\nSchedule:")
            for s in shifts:
                assigned = [w for w in workers if x[w, s].X > 0.5]
                uncov = int(slack[s].X + 0.5)
                print(f"  {s}: {assigned} (need={demand[s]}, uncovered={uncov})")


if __name__ == "__main__":
    multiobj_schedule()
