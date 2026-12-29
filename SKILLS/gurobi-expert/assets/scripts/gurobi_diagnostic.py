"""Inspect a Gurobi model, its coefficient ranges, infeasibility, and solution quality."""

import gurobipy as gp
from gurobipy import GRB


def diagnose(model):
    """Print model dimensions, coefficient ranges, and available condition estimates."""
    print("=" * 60)
    print("Model diagnostic report")
    print("=" * 60)

    print("\n[Dimensions]")
    print(
        f"  Variables: {model.NumVars} (binary {model.NumBinVars}, integer {model.NumIntVars})"
    )
    print(f"  Linear constraints: {model.NumConstrs}")
    print(f"  SOS: {model.NumSOS}")
    print(f"  Quadratic constraints: {model.NumQConstrs}")
    print(f"  General constraints: {model.NumGenConstrs}")
    print(f"  Nonlinear constraints: {getattr(model, 'NumNLConstrs', 0)}")
    print(f"  nonzero coefficients: {model.NumNZs}")
    print(
        f"  Type: MIP={model.IsMIP} QP={model.IsQP} QCP={model.IsQCP} MultiObj={model.IsMultiObj}"
    )

    print("\n[Coefficient ranges]")
    model.printStats()

    if model.Status in (GRB.OPTIMAL, GRB.SUBOPTIMAL):
        try:
            k = model.Kappa
            print("\n[Condition number]")
            print(f"  Kappa ≈ {k:.2e}")
            if k > 1e10:
                print("  ⚠️ Large condition number. Check numerical stability.")
        except (AttributeError, gp.GurobiError):
            pass


def extreme_coeffs(model, top=5):
    """Print the largest and smallest nonzero matrix coefficients."""
    vals = []
    for c in model.getConstrs():
        row = model.getRow(c)
        for i in range(row.size()):
            coef = row.getCoeff(i)
            if coef != 0:
                vals.append((abs(coef), coef, c.ConstrName, row.getVar(i).VarName))
    vals.sort()

    print(f"\nSmallest {top} nonzero coefficients:")
    for v in vals[:top]:
        print(f"  |{v[1]:+.2e}|  {v[2]} × {v[3]}")
    print(f"Largest {top} nonzero coefficients:")
    for v in vals[-top:]:
        print(f"  |{v[1]:+.2e}|  {v[2]} × {v[3]}")

    if vals:
        ratio = vals[-1][0] / vals[0][0] if vals[0][0] > 0 else float("inf")
        print(f"Ratio: {ratio:.2e}")
        if ratio > 1e9:
            print("  ⚠️ Large coefficient ratio. Consider rescaling.")


def diagnose_infeasibility(model, write_iis="infeasible.ilp"):
    """Resolve ambiguous status before computing an IIS."""
    if model.Status not in (GRB.INFEASIBLE, GRB.INF_OR_UNBD):
        print("No infeasibility reported")
        return

    if model.Status == GRB.INF_OR_UNBD:
        print("INF_OR_UNBD. Resolving to distinguish the outcomes...")
        model.Params.DualReductions = 0
        model.optimize()

    if model.Status == GRB.INFEASIBLE:
        print("Computing an IIS...")
        model.computeIIS()
        model.write(write_iis)
        print(f"IIS written to {write_iis}")

        iis_constr = [c.ConstrName for c in model.getConstrs() if c.IISConstr]
        iis_lb = [v.VarName for v in model.getVars() if v.IISLB]
        iis_ub = [v.VarName for v in model.getVars() if v.IISUB]

        print(
            f"\nIIS constraints ({len(iis_constr)}): {iis_constr[:10]}{'...' if len(iis_constr) > 10 else ''}"
        )
        print(f"IIS LB bounds ({len(iis_lb)}): {iis_lb[:10]}")
        print(f"IIS UB bounds ({len(iis_ub)}): {iis_ub[:10]}")


def solution_quality(model):
    """Inspect solution violations after a successful solve."""
    if not model.SolCount:
        return
    print("\n[Solution quality]")
    model.printQuality()


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python gurobi_diagnostic.py <model.mps/lp/rew>")
        sys.exit(1)
    m = gp.read(sys.argv[1])
    diagnose(m)
    extreme_coeffs(m)
    m.optimize()
    solution_quality(m)
    diagnose_infeasibility(m)
