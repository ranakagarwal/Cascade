"""
optimizer.py — MILP optimizer for CASCADE.

Provides:
- run_optimization(df, lane_capacity, labor_per_lane, labor_budget): the full
  pipeline as a callable function. Used by app.py for the dashboard.

- baseline_all_recycle / baseline_greedy: comparison baselines.

Can also be run directly as a script to test the optimization on batch_1.csv
with default parameters.
"""

import pandas as pd
import joblib
from pricing import pack_value_in_lane
from pulp import (
    LpProblem,
    LpMaximize,
    LpVariable,
    LpBinary,
    lpSum,
    PULP_CBC_CMD,
    value,
)


# ===== Default configuration (used when run as a script) =====

DEFAULT_LANE_CAPACITY = {
    "A": 20,
    "B": 80,
    "C": 50,
    "D": 1000,
}

DEFAULT_LABOR_PER_LANE = {
    "A": 4.0,
    "B": 2.0,
    "C": 1.0,
    "D": 0.25,
}

DEFAULT_LABOR_BUDGET = 200.0

LANES = ["A", "B", "C", "D"]


# ===== Helpers =====

def predict_grades(df, model_artifact):
    """Apply the trained classifier to predict each pack's grade."""
    model = model_artifact["model"]
    feature_columns = model_artifact["feature_columns"]

    drop_cols = [c for c in ["pack_id", "realized_grade"] if c in df.columns]
    features = df.drop(columns=drop_cols)
    X = pd.get_dummies(features, columns=["chemistry"])
    X = X.reindex(columns=feature_columns, fill_value=False)
    return model.predict(X)


def build_value_matrix(df):
    """For each pack, compute the dollar value in each lane (None if disallowed)."""
    return [
        {lane: pack_value_in_lane(row.to_dict(), lane) for lane in LANES}
        for _, row in df.iterrows()
    ]


# ===== Baselines =====

def baseline_all_recycle(value_matrix):
    """Every pack goes to Lane D. Returns total value."""
    return sum(v["D"] for v in value_matrix)


def baseline_greedy(value_matrix, lane_capacity, labor_per_lane, labor_budget):
    """Greedy heuristic respecting capacity and labor.

    For each pack (in batch order), pick the highest-value allowed lane that
    still has capacity AND fits in the remaining labor budget. Pack is skipped
    if no allowed lane works.
    """
    remaining_cap = dict(lane_capacity)
    labor_used = 0.0
    total = 0.0
    skipped = 0

    for vals in value_matrix:
        ranked = sorted(
            [(lane, v) for lane, v in vals.items() if v is not None],
            key=lambda pair: -pair[1],
        )
        assigned = False
        for lane, v in ranked:
            if remaining_cap[lane] > 0 and labor_used + labor_per_lane[lane] <= labor_budget:
                total += v
                remaining_cap[lane] -= 1
                labor_used += labor_per_lane[lane]
                assigned = True
                break
        if not assigned:
            skipped += 1

    return {"total_value": total, "labor_used": labor_used, "skipped": skipped}


# ===== Main entry point =====

def run_optimization(df, lane_capacity, labor_per_lane, labor_budget, model_artifact=None):
    """Run the full CASCADE optimization pipeline.

    Args:
        df: pandas DataFrame with pack data (must have pack_id, chemistry, soh, etc.).
        lane_capacity: dict mapping lane -> max packs allowed.
        labor_per_lane: dict mapping lane -> labor hours per pack.
        labor_budget: total available labor hours.
        model_artifact: pre-loaded {model, feature_columns} dict. Loaded from
            cascade_classifier.pkl if not provided.

    Returns a dict with:
        - df: DataFrame with predicted_grade, assigned_lane, realized_value columns
        - status: solver status (1 = optimal)
        - total_value, labor_used, labor_budget
        - lane_utilization: dict lane -> packs assigned
        - lane_capacity, labor_per_lane: echoed back for downstream display
        - crosstab: grade-by-lane assignment matrix
        - value_by_lane: DataFrame with total/average/count per lane
        - baseline_all_recycle: total value if every pack went to Lane D
        - baseline_greedy: dict with greedy heuristic results
    """
    if model_artifact is None:
        model_artifact = joblib.load("cascade_classifier.pkl")

    df = df.copy()
    df["predicted_grade"] = predict_grades(df, model_artifact)
    value_matrix = build_value_matrix(df)
    n_packs = len(df)

    # Build the MILP
    prob = LpProblem("CASCADE_Allocation", LpMaximize)

    x = {}
    for i in range(n_packs):
        for lane in LANES:
            if value_matrix[i][lane] is not None:
                x[(i, lane)] = LpVariable(f"x_{i}_{lane}", cat=LpBinary)

    # Objective
    prob += lpSum(value_matrix[i][lane] * x[(i, lane)] for (i, lane) in x.keys())

    # Constraint: each pack assigned to exactly one allowed lane
    for i in range(n_packs):
        allowed = [lane for lane in LANES if (i, lane) in x]
        prob += lpSum(x[(i, lane)] for lane in allowed) == 1

    # Constraint: lane capacities
    for lane in LANES:
        packs = [i for i in range(n_packs) if (i, lane) in x]
        if packs:
            prob += lpSum(x[(i, lane)] for i in packs) <= lane_capacity[lane]

    # Constraint: labor budget
    prob += lpSum(
        labor_per_lane[lane] * x[(i, lane)] for (i, lane) in x.keys()
    ) <= labor_budget

    # Solve
    prob.solve(PULP_CBC_CMD(msg=False))

    # Attach assignment results to df
    df["assigned_lane"] = ""
    df["realized_value"] = 0.0
    for (i, lane), var in x.items():
        if value(var) == 1:
            df.at[i, "assigned_lane"] = lane
            df.at[i, "realized_value"] = value_matrix[i][lane]

    total_value = value(prob.objective)
    labor_used = sum(
        labor_per_lane[lane] for (i, lane) in x.keys() if value(x[(i, lane)]) == 1
    )

    lane_util = {
        lane: sum(1 for i in range(n_packs) if (i, lane) in x and value(x[(i, lane)]) == 1)
        for lane in LANES
    }

    crosstab = pd.crosstab(df["predicted_grade"], df["assigned_lane"], margins=True)
    value_by_lane = (
        df[df["assigned_lane"] != ""]
        .groupby("assigned_lane")["realized_value"]
        .agg(total="sum", average="mean", count="count")
        .round(2)
    )

    # Baselines
    recycle_value = baseline_all_recycle(value_matrix)
    greedy_result = baseline_greedy(value_matrix, lane_capacity, labor_per_lane, labor_budget)

    return {
        "df": df,
        "status": prob.status,
        "total_value": total_value,
        "labor_used": labor_used,
        "labor_budget": labor_budget,
        "lane_utilization": lane_util,
        "lane_capacity": lane_capacity,
        "labor_per_lane": labor_per_lane,
        "crosstab": crosstab,
        "value_by_lane": value_by_lane,
        "baseline_all_recycle": recycle_value,
        "baseline_greedy": greedy_result,
    }


# ===== Run as a script (preserves the old CLI behavior) =====

if __name__ == "__main__":
    BATCH_FILE = "batch_1.csv"
    df = pd.read_csv(BATCH_FILE)

    print(f"Loaded {len(df)} packs from {BATCH_FILE}")
    print(f"Lane capacities: {DEFAULT_LANE_CAPACITY}")
    print(f"Labor per pack: {DEFAULT_LABOR_PER_LANE}")
    print(f"Labor budget: {DEFAULT_LABOR_BUDGET} hours")

    print("\nRunning optimization...")
    result = run_optimization(
        df,
        DEFAULT_LANE_CAPACITY,
        DEFAULT_LABOR_PER_LANE,
        DEFAULT_LABOR_BUDGET,
    )

    status_label = "OPTIMAL" if result["status"] == 1 else f"NOT OPTIMAL (status {result['status']})"
    print(f"  Solver status: {status_label}")

    print(f"\nTotal recovered value: ${result['total_value']:,.2f}")
    print(
        f"Labor used: {result['labor_used']:.1f} / "
        f"{result['labor_budget']:.1f} hours "
        f"({result['labor_used'] / result['labor_budget']:.0%})"
    )

    print("\nLane utilization:")
    for lane in LANES:
        n = result["lane_utilization"][lane]
        cap = result["lane_capacity"][lane]
        labor = n * result["labor_per_lane"][lane]
        print(f"  Lane {lane}: {n:>3} / {cap} packs   labor used: {labor:>5.1f} hours")

    print("\nGrade → Lane assignment matrix:")
    print(result["crosstab"])

    print("\nValue captured per lane:")
    print(result["value_by_lane"])

    result["df"].to_csv("allocation_result.csv", index=False)

    print("\n" + "=" * 60)
    print("Optimizer vs. baselines")
    print("=" * 60)

    greedy = result["baseline_greedy"]
    total = result["total_value"]
    recycle = result["baseline_all_recycle"]

    print(f"  All-to-D:        ${recycle:>12,.0f}")
    print(f"  Greedy:          ${greedy['total_value']:>12,.0f}  (skipped {greedy['skipped']} packs)")
    print(f"  Optimizer:       ${total:>12,.0f}")
    print()
    print(f"  Opt vs greedy:   +${total - greedy['total_value']:,.2f}  "
          f"({total / greedy['total_value'] - 1:+.2%})")
    print(f"  Opt vs all-D:    +${total - recycle:,.2f}  "
          f"({total / recycle - 1:+.2%})")