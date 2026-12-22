"""
WP8 - Branch and Bound (PuLP) | Group 13, Case 13
Hospital Service Activation and Volume

This script solves:
1) The root LP relaxation.
2) Every LP subproblem in the complete branch-and-bound tree shown in the report.
3) The original full MILP.

The branch decisions are explicitly listed in TREE_NODES so the reported tree
can be reproduced. PuLP/CBC solves every node; the script does not pretend to
generate the branching-variable choices automatically.

Install:
    py -m pip install "pulp==2.9.0"
Run:
    py wp8_case13_branch_and_bound.py
"""

import pulp as pl

SERVICES = ["MRI", "CT", "Ultrasound", "X-ray", "Laboratory"]
VALUE = [16, 21, 35, 27, 17]

OPENING_COST = [7, 11, 6, 7, 11]
RESOURCES = {
    "Clinical staff": ([1, 4, 7, 3, 2], 45),
    "Equipment time": ([7, 4, 1, 2, 2], 56),
    "Operating budget": ([1, 4, 3, 1, 6], 53),
    "Maintenance time": ([4, 5, 3, 7, 4], 61),
    "Patient-flow capacity": ([4, 1, 2, 6, 7], 55),
}

# A branch is (family, zero-based index, sense, RHS).
# x indices are production variables; y indices are opening variables.
TREE_NODES = {
    "N10": [],
    "N20": [("y", 3, "<=", 0)],
    "N21": [("y", 3, ">=", 1)],
    "N30": [("y", 3, ">=", 1), ("y", 2, "<=", 0)],
    "N31": [("y", 3, ">=", 1), ("y", 2, ">=", 1)],
    "N40": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4)],
    "N41": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, ">=", 5)],
    "N50": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, "<=", 3)],
    "N51": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4)],
    "N60": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, "<=", 0)],
    "N61": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, ">=", 1)],
    "N70": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, ">=", 1), ("x", 0, "<=", 5)],
    "N71": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, ">=", 1), ("x", 0, ">=", 6)],
    "N80": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, ">=", 1), ("x", 0, "<=", 5), ("x", 3, "<=", 4)],
    "N81": [("y", 3, ">=", 1), ("y", 2, ">=", 1), ("x", 2, "<=", 4), ("x", 3, ">=", 4), ("y", 0, ">=", 1), ("x", 0, "<=", 5), ("x", 3, ">=", 5)],
}

def build_model(relax=True, branches=()):
    model = pl.LpProblem("Case13_Hospital_Service_Activation", pl.LpMaximize)
    x_cat = pl.LpContinuous if relax else pl.LpInteger
    y_cat = pl.LpContinuous if relax else pl.LpBinary

    x = [pl.LpVariable(f"x{i+1}", lowBound=0, upBound=6, cat=x_cat) for i in range(5)]
    y = [pl.LpVariable(f"y{i+1}", lowBound=0, upBound=1, cat=y_cat) for i in range(5)]

    model += pl.lpSum(VALUE[i] * x[i] for i in range(5)) - \
             pl.lpSum(OPENING_COST[i] * y[i] for i in range(5))

    for name, (coeffs, cap) in RESOURCES.items():
        model += pl.lpSum(coeffs[i] * x[i] for i in range(5)) <= cap, name

    for i in range(5):
        model += x[i] >= 2 * y[i], f"Min_volume_{i+1}"
        model += x[i] <= 6 * y[i], f"Max_volume_{i+1}"

    model += pl.lpSum(y) <= 3, "At_most_three_services"

    for family, i, sense, rhs in branches:
        v = x[i] if family == "x" else y[i]
        if sense == "<=":
            model += v <= rhs
        elif sense == ">=":
            model += v >= rhs
        else:
            raise ValueError(f"Unknown branch sense: {sense}")

    return model, x, y

def solve_node(name, branches, relax=True):
    model, x, y = build_model(relax=relax, branches=branches)
    status_code = model.solve(pl.PULP_CBC_CMD(msg=False))
    status = pl.LpStatus[status_code]
    if status != "Optimal":
        print(f"{name:>4} | {status}")
        return None
    z = pl.value(model.objective)
    xv = [pl.value(v) for v in x]
    yv = [pl.value(v) for v in y]
    print(f"{name:>4} | Z={z:10.6f} | x={tuple(round(v,6) for v in xv)} | "
          f"y={tuple(round(v,6) for v in yv)}")
    return z, xv, yv

def main():
    print("WP8 - CASE 13 - PYTHON / PuLP")
    print("All objective values are in thousand EGP.")
    print("\nCOMPLETE TREE: LP RELAXATION AT EACH NODE")
    node_results = {}
    for node, branches in TREE_NODES.items():
        node_results[node] = solve_node(node, branches, relax=True)

    print("\nFULL INTEGER MODEL")
    integer_result = solve_node("MILP", [], relax=False)

    print("\nEXPECTED CHECKS")
    if node_results["N10"] and integer_result:
        print("Root LP bound:", round(node_results["N10"][0], 6))
        print("Integer optimum:", round(integer_result[0], 6))
        print("Expected x = (5, 0, 4, 4, 0)")
        print("Expected y = (1, 0, 1, 1, 0)")
        print("Integrality gap (%):",
              round((node_results["N10"][0] - integer_result[0]) /
                    node_results["N10"][0] * 100, 4))

if __name__ == "__main__":
    main()
