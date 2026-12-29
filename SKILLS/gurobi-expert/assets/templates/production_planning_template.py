"""Balance production, outsourcing, and inventory over a planning horizon."""

import gurobipy as gp
from gurobipy import GRB


class Instance:
    """Edit these parameters to adapt the planning instance."""

    def __init__(self):
        self.period_num = 7
        self.raw_material_cost = 90
        self.unit_product_time = 5
        self.price = 300
        self.init_employee_num = 1000
        self.init_inventory = 15000
        self.normal_unit_salary = 30
        self.overtime_unit_salary = 40
        self.work_day_num = 20
        self.work_time_each_day = 8
        self.overtime_upper_limit = 20
        self.outsource_unit_cost = 200
        self.unit_inventory_cost = 15
        self.unit_shortage_cost = 35
        self.hire_cost = 5000
        self.fire_cost = 8000
        self.inventory_LB_of_last_month = 10000
        self.demand = [0, 20000, 40000, 42000, 35000, 19000, 18500]
        self.fixed_monthly_cost = 15000


def build_and_solve(ins):
    T = list(range(1, ins.period_num))
    M = max(ins.demand)

    with gp.Env() as env, gp.Model(env=env, name="production") as m:
        x = m.addVars(T, vtype=GRB.INTEGER, name="x")
        y = m.addVars(T, vtype=GRB.INTEGER, name="y")
        z = m.addVars(T, vtype=GRB.BINARY, name="z")
        inventory = m.addVars([0] + T, vtype=GRB.INTEGER, name="inventory")
        e = m.addVars(T, lb=-GRB.INFINITY, vtype=GRB.INTEGER, name="e")
        L = m.addVars(T, vtype=GRB.INTEGER, name="L")
        H = m.addVars(T, vtype=GRB.INTEGER, name="H")
        F = m.addVars(T, vtype=GRB.INTEGER, name="F")
        P = m.addVars([0] + T, vtype=GRB.INTEGER, name="P")
        overtime = m.addVars(T, lb=0, name="overtime")
        S = m.addVars(T, vtype=GRB.INTEGER, name="S")

        m.addConstr(inventory[0] == ins.init_inventory)
        m.addConstr(P[0] == ins.init_employee_num)
        m.addConstr(inventory[T[-1]] >= ins.inventory_LB_of_last_month)

        for i in T:
            m.addConstr(
                inventory[i - 1] + x[i] + y[i] + e[i] == ins.demand[i], name=f"bal_{i}"
            )
            m.addConstr(
                inventory[i - 1] + x[i] + y[i] - S[i] == inventory[i], name=f"inv_{i}"
            )
            m.addConstr(S[i] == ins.demand[i] - L[i], name=f"sale_{i}")
            m.addConstr(P[i - 1] + H[i] - F[i] == P[i], name=f"emp_{i}")
            m.addConstr(
                ins.unit_product_time * x[i]
                <= ins.work_time_each_day * ins.work_day_num * P[i] + overtime[i],
                name=f"time_{i}",
            )
            m.addConstr(overtime[i] <= ins.overtime_upper_limit * P[i], name=f"ot_{i}")

            m.addConstr(e[i] - M * z[i] <= 0, name=f"z1_{i}")
            m.addConstr(-(e[i] - 1) - M * (1 - z[i]) <= 0, name=f"z2_{i}")
            m.addConstr(L[i] - e[i] - M * (1 - z[i]) <= 0, name=f"L1_{i}")
            m.addConstr(e[i] - L[i] - M * (1 - z[i]) <= 0, name=f"L2_{i}")

        m.setObjective(
            gp.quicksum(
                ins.price * S[i]
                - ins.raw_material_cost * x[i]
                - ins.outsource_unit_cost * y[i]
                - ins.overtime_unit_salary * overtime[i]
                - P[i]
                * (ins.normal_unit_salary * ins.work_time_each_day * ins.work_day_num)
                - ins.fixed_monthly_cost
                - ins.unit_inventory_cost * inventory[i]
                - ins.unit_shortage_cost * L[i]
                - ins.hire_cost * H[i]
                - ins.fire_cost * F[i]
                for i in T
            ),
            GRB.MAXIMIZE,
        )

        m.Params.TimeLimit = 300
        m.optimize()

        if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) and m.SolCount > 0:
            print(f"\nOptimal net revenue: {m.ObjVal:,.2f} CNY\n")
            header = f"{'Month':>3} {'Output':>8} {'External':>8} {'Shortage':>8} {'Sales':>8} {'Stock':>8} {'Staff':>6} {'OT hours':>8}"
            print(header)
            print("-" * len(header))
            print(
                f"{'0':>3} {'—':>8} {'—':>8} {'—':>8} {'—':>8} "
                f"{int(inventory[0].X):>8} {int(P[0].X):>6} {'—':>8}"
            )
            for i in T:
                print(
                    f"{i:>3} {int(x[i].X):>8} {int(y[i].X):>8} "
                    f"{int(L[i].X):>8} {int(S[i].X):>8} "
                    f"{int(inventory[i].X):>8} {int(P[i].X):>6} "
                    f"{overtime[i].X:>8.1f}"
                )
        else:
            print(f"Solve failed: status={m.Status}")


if __name__ == "__main__":
    build_and_solve(Instance())
