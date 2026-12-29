"""A time-indexed sliding puzzle model using state and move indicators."""

import gurobipy as gp
from gurobipy import GRB


def solve_puzzle(init_state, target_state, neighbors, K_max):
    """Find a sequence of adjacent moves within the supplied horizon."""
    items = list(init_state.keys())
    positions = list(neighbors.keys())

    # State 0 is fixed. Only transitions 1 through K_max can move a tile.
    steps = range(1, K_max + 1)
    arcs = [(p, q) for p in positions for q in neighbors[p] if p != q]
    m = gp.Model("puzzle")
    m.Params.TimeLimit = 300
    x = m.addVars(range(K_max + 1), items, positions, vtype=GRB.BINARY, name="x")
    y = m.addVars(steps, items, arcs, vtype=GRB.BINARY, name="y")
    m.setObjective(y.sum(), GRB.MINIMIZE)

    for i in items:
        m.addConstr(x[0, i, init_state[i]] == 1)
        m.addConstr(x[K_max, i, target_state[i]] == 1)
    for k in range(K_max + 1):
        for i in items:
            m.addConstr(x.sum(k, i, "*") == 1)
        for p in positions:
            m.addConstr(x.sum(k, "*", p) <= 1)

    for k in steps:
        moves = y.sum(k, "*", "*", "*")
        m.addConstr(moves <= 1)
        if k > 1:
            # Break the symmetry of idle steps by placing them at the end.
            m.addConstr(moves <= y.sum(k - 1, "*", "*", "*"))
        for p in positions:
            m.addConstr(y.sum(k, "*", "*", p) <= 1 - x.sum(k - 1, "*", p))
            for i in items:
                m.addConstr(
                    x[k, i, p]
                    == x[k - 1, i, p] - y.sum(k, i, p, "*") + y.sum(k, i, "*", p),
                    name=f"update_{k}_{i}_{p}",
                )

    m.optimize()

    if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT) and m.SolCount > 0:
        total_moves = int(m.ObjVal + 0.5)
        label = "Minimum moves" if m.Status == GRB.OPTIMAL else "Incumbent moves"
        print(f"{label}: {total_moves}")
        for (k, i, p, q), move in y.items():
            if move.X > 0.5:
                print(f"  Move {k}: tile {i} from {p} to {q}")
        return total_moves
    return None


if __name__ == "__main__":

    def build_grid_neighbors(rows=3, cols=3):
        neigh = {}
        for i in range(rows):
            for j in range(cols):
                p = i * cols + j
                neigh[p] = []
                if i > 0:
                    neigh[p].append((i - 1) * cols + j)
                if i < rows - 1:
                    neigh[p].append((i + 1) * cols + j)
                if j > 0:
                    neigh[p].append(i * cols + j - 1)
                if j < cols - 1:
                    neigh[p].append(i * cols + j + 1)
        return neigh

    neighbors = build_grid_neighbors(3, 3)

    init_state = {0: 0, 1: 1, 2: 2, 3: 3, 4: 7, 5: 4, 6: 6, 7: 8}
    target_state = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6, 7: 7}

    solve_puzzle(init_state, target_state, neighbors, K_max=5)
