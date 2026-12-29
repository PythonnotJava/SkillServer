"""Monitor a solve and demonstrate termination criteria and lazy constraint hooks."""

import time
import gurobipy as gp
from gurobipy import GRB


def mycallback(model, where):
    """Observe MIP progress and optionally stop after a target or limit."""
    if where == GRB.Callback.MIP:
        nodecnt = model.cbGet(GRB.Callback.MIP_NODCNT)
        objbst = model.cbGet(GRB.Callback.MIP_OBJBST)
        objbnd = model.cbGet(GRB.Callback.MIP_OBJBND)
        solcnt = model.cbGet(GRB.Callback.MIP_SOLCNT)

        if solcnt > 0 and abs(objbst - objbnd) < 0.1 * abs(objbst):
            print("Stopping early at a gap below 10%")
            model.terminate()

        if nodecnt >= 100000 and solcnt > 0:
            print("Stopping at the node limit")
            model.terminate()

    elif where == GRB.Callback.MIPSOL:
        obj = model.cbGet(GRB.Callback.MIPSOL_OBJ)
        nodecnt = model.cbGet(GRB.Callback.MIPSOL_NODCNT)
        print(f"New incumbent: obj={obj:.4f} at node {nodecnt}")

        if not hasattr(model, "_first_sol_time"):
            model._first_sol_time = time.time()
            print("First incumbent found. Stopping in 60 seconds.")

    if hasattr(model, "_first_sol_time"):
        if time.time() - model._first_sol_time > 60:
            model.terminate()


def lazy_callback(model, where):
    """Enforce the incompatible item pairs supplied in model._conflicts."""
    if where == GRB.Callback.MIPSOL:
        values = model.cbGetSolution(model._x)
        for i, j in model._conflicts:
            if values[i] + values[j] > 1.5:
                model.cbLazy(model._x[i] + model._x[j] <= 1)


def demo():
    m = gp.Model("demo")
    n = 20
    x = m.addVars(n, vtype=GRB.BINARY, name="x")
    profit = [i * 3 + 2 for i in range(n)]
    weight = [i * 2 + 1 for i in range(n)]
    m.addConstr(gp.quicksum(weight[i] * x[i] for i in range(n)) <= 50)
    m.setObjective(gp.quicksum(profit[i] * x[i] for i in range(n)), GRB.MAXIMIZE)

    m._x = x
    m._conflicts = [(0, 1), (2, 3)]
    m.Params.LazyConstraints = 1

    def callback(model, where):
        lazy_callback(model, where)
        mycallback(model, where)

    m.optimize(callback)
    if m.SolCount:
        print(f"\nFinal: obj={m.ObjVal}")


if __name__ == "__main__":
    demo()
