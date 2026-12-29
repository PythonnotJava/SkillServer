"""Nonlinear regression and nonlinear constraints in gurobipy."""

import gurobipy as gp
from gurobipy import GRB, nlfunc


def nonlinear_regression():
    xs = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    ys = [1.05, 1.7, 2.75, 4.6, 7.4, 12.2, 20.1]
    n = len(xs)

    m = gp.Model("regression")

    a = m.addVar(lb=0.1, ub=5.0, name="a")
    b = m.addVar(lb=-2.0, ub=2.0, name="b")
    c = m.addVar(lb=-GRB.INFINITY, ub=GRB.INFINITY, name="c")

    r = m.addVars(n, lb=-GRB.INFINITY, name="r")

    for i, xi in enumerate(xs):
        m.addConstr(r[i] == a * nlfunc.exp(b * xi) + c - ys[i])

    m.setObjective(gp.quicksum(r[i] * r[i] for i in range(n)), GRB.MINIMIZE)

    m.Params.OptimalityTarget = 1
    m.Params.NonConvex = 2
    m.optimize()

    if m.Status in (GRB.OPTIMAL, GRB.LOCALLY_OPTIMAL):
        print(f"a = {a.X:.4f}")
        print(f"b = {b.X:.4f}")
        print(f"c = {c.X:.4f}")
        print(f"SSE = {m.ObjVal:.6f}")


def nonlinear_constraint_example():
    m = gp.Model("nl_demo")
    x = m.addVar(lb=0, ub=5, name="x")
    y = m.addVar(lb=-3, ub=3, name="y")

    # Give each nonlinear expression a result variable and bound the result.
    wave = m.addVar(lb=-2, ub=1.2, name="wave")
    growth = m.addVar(lb=1.5, name="growth")
    ratio = m.addVar(lb=0.3, ub=0.3, name="ratio")
    power = m.addVar(ub=4, name="power")
    m.addConstr(wave == nlfunc.sin(x) + nlfunc.cos(y))
    m.addConstr(growth == nlfunc.sqrt(x + 1) + nlfunc.exp(-y))
    m.addConstr(ratio == nlfunc.tanh(x - y))
    m.addConstr(power == nlfunc.signpow(x, 2))

    m.setObjective(x + y, GRB.MAXIMIZE)

    m.optimize()
    if m.Status == GRB.OPTIMAL:
        print(f"Global optimum: x={x.X:.4f}, y={y.X:.4f}, obj={m.ObjVal:.4f}")


def nl_barrier_example():
    m = gp.Model("nlp_barrier")
    n = 5
    x = m.addVars(n, lb=0.1, ub=10, name="x")

    log_sum = m.addVar(lb=1, name="log_sum")
    m.addConstr(log_sum == sum(nlfunc.log(x[i]) for i in range(n)))

    obj = m.addVar(lb=-GRB.INFINITY, name="obj")
    m.addConstr(obj == sum(x[i] * nlfunc.exp(-x[i]) for i in range(n)))
    m.setObjective(obj, GRB.MINIMIZE)

    m.Params.OptimalityTarget = 1
    m.Params.NLBarIterLimit = 500
    m.optimize()

    if m.Status in (GRB.OPTIMAL, GRB.LOCALLY_OPTIMAL):
        print("Local optimum:")
        for i in range(n):
            print(f"  x[{i}] = {x[i].X:.4f}")
        print(f"Objective: {m.ObjVal:.6f}")
        print(f"NL Barrier iterations: {m.NLBarIterCount}")


if __name__ == "__main__":
    print("--- Nonlinear regression ---")
    nonlinear_regression()
    print("\n--- Nonlinear constraint demo ---")
    nonlinear_constraint_example()
    print("\n--- NL Barrier ---")
    nl_barrier_example()
