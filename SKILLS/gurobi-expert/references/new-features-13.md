# Migrating models to Gurobi 13

Check `gp.gurobi.version()` in the interpreter used by the project. Keep a baseline solve from the original environment and record any nondefault parameters. The [Gurobi 13 release notes](https://docs.gurobi.com/projects/optimizer/en/13.0/reference/releasenotes/changes.html) describe changes by API.

## Decisions that can change results

| Area | What to review |
| --- | --- |
| Nonlinear barrier | The preview solver can target local solutions for eligible continuous nonconvex models. Make the target explicit and report whether a global bound exists. |
| PDHG | Benchmark the first-order LP method on large sparse instances. Check the installed build, hardware support, tolerances, and basis requirements before choosing GPU execution. |
| Nonlinear expressions | Use result equations with `nlfunc`, including `tanh` and `signpow` where applicable. Check expressions at domain boundaries. |
| Function constraints | Review deprecated univariate function-constraint calls. Distinguish an intended piecewise approximation from an exact nonlinear relation before migrating. |
| Solution pool | Prefer `PoolNX` and `PoolNObjVal` for the selected solution. Test report generation with multiple solutions. |
| Heuristics and termination | Review NoRel limits, callback-settable parameters, and termination handling. Compare time to first solution separately from proof time. |

## Migration checks

1. Confirm that the Python package and linked native library match the intended environment.
2. Run small regression cases with known feasible, infeasible, and time-limited outcomes. Capture deprecation warnings.
3. Compare constraint violations, objective components, solution counts, and statuses. Several different decisions may tie for the same objective.
4. Validate downstream integrations that consume solver logs, JSON solutions, callback data, or model exports.
5. Retune only after checking the model and results. Keep version-specific experiments separate from the portable baseline.
