"""
app.py — CASCADE interactive dashboard with theme toggle.

Loads a battery pack batch, runs the classifier and the MILP optimizer,
and presents the results across six tabs. Includes a small button at
the top right to switch between dark and light themes matching the
slide deck palette.
"""

import streamlit as st
import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, confusion_matrix
from optimizer import run_optimization

# Page config — must be the first Streamlit call
st.set_page_config(page_title="CASCADE", page_icon="🔋", layout="wide")

# ===== THEME SYSTEM =====
# Two modes using the exact palette from the slide deck.

THEMES = {
    "dark": {
        "bg": "#152025",
        "sidebar_bg": "#1E2D34",
        "card_bg": "#1E2D34",
        "text": "#F0F4F1",
        "subtle_text": "#A9B5BD",
        "primary": "#6D9121",
        "accent": "#A9F00F",
        "next_icon": "☀️",
        "next_label": "Light mode",
    },
    "light": {
        "bg": "#F0F4F1",
        "sidebar_bg": "#D7E5D8",
        "card_bg": "#FFFFFF",
        "text": "#152025",
        "subtle_text": "#52606D",
        "primary": "#6D9121",
        "accent": "#547808",
        "next_icon": "🌙",
        "next_label": "Dark mode",
    },
}

if "theme" not in st.session_state:
    st.session_state.theme = "dark"

theme = THEMES[st.session_state.theme]

# Theme toggle — small button in the top right
_spacer, _toggle = st.columns([14, 1])
with _toggle:
    if st.button(
        theme["next_icon"],
        help=f"Switch to {theme['next_label']}",
        use_container_width=True,
        key="theme_toggle_btn",
    ):
        st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
        st.rerun()

# Inject CSS to apply the current theme
st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {theme['bg']};
    }}
    .stApp, .stApp p, .stApp div, .stApp span, .stApp label, .stApp li {{
        color: {theme['text']};
    }}
    [data-testid="stSidebar"] {{
        background-color: {theme['sidebar_bg']};
    }}
    [data-testid="stSidebar"] * {{
        color: {theme['text']};
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {theme['text']} !important;
    }}
    [data-testid="stMetricValue"] {{
        color: {theme['text']} !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {theme['subtle_text']} !important;
    }}
    [data-testid="stMetricDelta"] {{
        color: {theme['primary']} !important;
    }}
    .stTabs [data-baseweb="tab"] {{
        color: {theme['subtle_text']};
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        color: {theme['primary']} !important;
        border-bottom-color: {theme['primary']} !important;
    }}
    div[data-testid="stExpander"] summary {{
        color: {theme['text']} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# Header
st.title("CASCADE")
st.write(
    "**C**apacity-**A**ware **S**orting & **C**ascade **A**llocation **D**ecision **E**ngine"
)
st.write(
    "Battery pack triage and allocation tool — load a batch, see predicted grades, "
    "and find the daily allocation plan that maximizes recovered value."
)

# Lane configuration (held fixed; labor budget is interactive via the sidebar)
LANE_CAPACITY = {"A": 20, "B": 80, "C": 50, "D": 1000}
LABOR_PER_LANE = {"A": 4.0, "B": 2.0, "C": 1.0, "D": 0.25}

# Load the trained classifier
artifact = joblib.load("cascade_classifier.pkl")
model = artifact["model"]
feature_columns = artifact["feature_columns"]

# ===== Sidebar =====

st.sidebar.header("Choose a batch")
dataset_choice = st.sidebar.selectbox(
    "Sample dataset",
    [
        "batch_1.csv — balanced fleet",
        "batch_2.csv — heavy-use fleet",
        "batch_3.csv — newer fleet",
        "test_boundary.csv — boundary cases",
        "test_all_grade_a.csv — all Grade A",
        "test_all_grade_d.csv — all Grade D",
    ],
)
filename = dataset_choice.split()[0]
df_input = pd.read_csv(filename)

st.sidebar.header("Optimizer settings")
labor_budget = st.sidebar.slider(
    "Labor budget (hours/day)",
    min_value=50,
    max_value=400,
    value=200,
    step=10,
    help="Total available labor hours per day. Reduce this to see the optimizer push more packs to low-labor lanes (D) and produce a wider gap over greedy heuristics.",
)

st.sidebar.caption(
    f"Lane capacities: A={LANE_CAPACITY['A']}, B={LANE_CAPACITY['B']}, "
    f"C={LANE_CAPACITY['C']}, D={LANE_CAPACITY['D']}"
)
st.sidebar.caption(
    f"Labor per pack: A={LABOR_PER_LANE['A']}h, B={LABOR_PER_LANE['B']}h, "
    f"C={LABOR_PER_LANE['C']}h, D={LABOR_PER_LANE['D']}h"
)

# ===== Run optimizer =====

with st.spinner("Running optimizer..."):
    result = run_optimization(
        df_input,
        LANE_CAPACITY,
        LABOR_PER_LANE,
        float(labor_budget),
        model_artifact={"model": model, "feature_columns": feature_columns},
    )

df = result["df"]
accuracy = accuracy_score(df["realized_grade"], df["predicted_grade"])
greedy = result["baseline_greedy"]
greedy_uplift = (result["total_value"] / greedy["total_value"]) - 1 if greedy["total_value"] > 0 else 0

# ===== Headline metric row =====

col1, col2, col3, col4 = st.columns(4)
col1.metric("Packs in batch", len(df))
col2.metric("Classifier accuracy", f"{accuracy:.1%}")
col3.metric("Value captured", f"${result['total_value']:,.0f}")
col4.metric("vs Greedy", f"{greedy_uplift:+.1%}")

# ===== Tabs =====

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Data preview",
    "Grade distributions",
    "Confusion matrix",
    "Feature importance",
    "Allocation",
    "Optimizer vs Baselines",
])

# --- Tab 1: Data preview ---

with tab1:
    st.subheader("First 20 rows of the batch")

    with st.expander("📖 What do these columns mean? (click to expand)"):
        st.markdown(
            """
| Column | Type | Description |
|---|---|---|
| **Pack ID** | string | Unique identifier for each battery pack |
| **Chemistry** | string | Battery chemistry — affects material recovery value |
| **SoH (%)** | percentage | State of Health: % of original capacity remaining |
| **Cycles** | integer | Number of charge/discharge cycles |
| **Age (yr)** | years | Pack age since manufacture |
| **Cosmetic** | 1–5 | Physical condition (5 = pristine, 1 = damaged) |
| **Mass (kg)** | kg | Pack mass — drives Lane D recovery value |
| **Actual** | A/B/C/D | Ground-truth grade |
| **Predicted** | A/B/C/D | Classifier's predicted grade |
| **Assigned lane** | A/B/C/D | Optimizer's lane assignment |
| **Realized value ($)** | dollars | $ value of this pack in its assigned lane |

**Grade codes:**
- **A** — Healthy → automotive resale
- **B** — Moderate degradation → BESS / stationary storage
- **C** — Degraded but functional → backup power
- **D** — Too degraded → material recovery
            """
        )

    st.dataframe(
        df.head(20),
        column_config={
            "pack_id": st.column_config.TextColumn("Pack ID"),
            "chemistry": st.column_config.TextColumn("Chemistry"),
            "soh": st.column_config.NumberColumn("SoH (%)", format="%.1f"),
            "cycle_count": st.column_config.NumberColumn("Cycles"),
            "age_years": st.column_config.NumberColumn("Age (yr)", format="%.1f"),
            "cosmetic_score": st.column_config.NumberColumn("Cosmetic"),
            "mass_kg": st.column_config.NumberColumn("Mass (kg)", format="%.1f"),
            "realized_grade": st.column_config.TextColumn("Actual"),
            "predicted_grade": st.column_config.TextColumn("Predicted"),
            "assigned_lane": st.column_config.TextColumn("Assigned"),
            "realized_value": st.column_config.NumberColumn("Value ($)", format="$%.2f"),
        },
        width="stretch",
        hide_index=True,
    )
    st.caption(f"Showing 20 of {len(df)} rows.")

# --- Tab 2: Grade distributions ---

with tab2:
    st.subheader("Predicted vs. actual grade distributions")
    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("**Predicted**")
        st.bar_chart(df["predicted_grade"].value_counts().sort_index())
    with col_right:
        st.markdown("**Actual (ground truth)**")
        st.bar_chart(df["realized_grade"].value_counts().sort_index())
    st.caption("If these two charts match closely, the classifier is well-calibrated.")

# --- Tab 3: Confusion matrix ---

with tab3:
    st.subheader("Confusion matrix")
    st.caption("Rows = actual grade. Columns = predicted grade. Diagonal cells = correct predictions.")
    cm = confusion_matrix(
        df["realized_grade"], df["predicted_grade"], labels=["A", "B", "C", "D"]
    )
    cm_df = pd.DataFrame(cm, index=["A", "B", "C", "D"], columns=["A", "B", "C", "D"])
    st.dataframe(cm_df, width="stretch")

    n_correct = sum(cm[i][i] for i in range(4))
    n_total = int(cm.sum())
    st.success(f"**{n_correct} correct out of {n_total} packs** ({accuracy:.2%} accuracy)")

# --- Tab 4: Feature importance ---

with tab4:
    st.subheader("Which features the classifier relied on")
    importance = pd.Series(
        model.feature_importances_, index=feature_columns
    ).sort_values(ascending=False)
    st.bar_chart(importance)
    st.caption("SoH and cosmetic_score should dominate — they're the features that actually determine the grade. Chemistry should be near zero.")

# --- Tab 5: Allocation ---

with tab5:
    st.subheader("Optimal allocation across lanes")

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total value", f"${result['total_value']:,.0f}")
    col_b.metric(
        "Labor used",
        f"{result['labor_used']:.1f} / {result['labor_budget']:.0f} hr",
        f"{result['labor_used'] / result['labor_budget']:.0%} utilized",
    )
    status_str = "OPTIMAL" if result["status"] == 1 else "NOT OPTIMAL"
    col_c.metric("Solver status", status_str)

    st.markdown("### Lane utilization")
    assigned_df = pd.DataFrame(
        {"Packs assigned": [result["lane_utilization"][lane] for lane in ["A", "B", "C", "D"]]},
        index=["A", "B", "C", "D"],
    )
    st.bar_chart(assigned_df)
    util_caption = "  •  ".join(
        f"Lane {lane}: {result['lane_utilization'][lane]} / {LANE_CAPACITY[lane]} ({result['lane_utilization'][lane] / LANE_CAPACITY[lane]:.0%})"
        for lane in ["A", "B", "C", "D"]
    )
    st.caption(util_caption)

    col_left, col_right = st.columns(2)
    with col_left:
        st.markdown("### Grade → Lane crosstab")
        st.caption("Rows = predicted grade, columns = assigned lane")
        st.dataframe(result["crosstab"], width="stretch")
    with col_right:
        st.markdown("### Value per lane")
        st.dataframe(result["value_by_lane"], width="stretch")

# --- Tab 6: Optimizer vs Baselines ---

with tab6:
    st.subheader("Optimizer vs. baseline heuristics")
    st.caption("How much value does the MILP capture compared to (1) sending every pack to recycling (status quo at most facilities), and (2) a greedy heuristic that picks each pack's highest-value allowed lane in order?")

    total = result["total_value"]
    recycle = result["baseline_all_recycle"]
    greedy_total = greedy["total_value"]

    col1, col2, col3 = st.columns(3)
    col1.metric("All-to-D (status quo)", f"${recycle:,.0f}")
    col2.metric(
        "Greedy heuristic",
        f"${greedy_total:,.0f}",
        f"{greedy['skipped']} packs skipped" if greedy["skipped"] > 0 else "0 skipped",
        delta_color="inverse",
    )
    col3.metric(
        "CASCADE optimizer (MILP)",
        f"${total:,.0f}",
        f"+{greedy_uplift:.1%} vs greedy",
    )

    st.markdown("### Side-by-side comparison")
    comparison_df = pd.DataFrame(
        {"Total value ($)": [recycle, greedy_total, total]},
        index=["All-to-D", "Greedy", "CASCADE optimizer"],
    )
    st.bar_chart(comparison_df)

    uplift_greedy = total - greedy_total
    uplift_recycle = total - recycle
    pct_recycle = (uplift_recycle / recycle) if recycle > 0 else 0

    st.success(
        f"**Optimizer captures \\${uplift_greedy:,.0f} more than greedy "
        f"(+{greedy_uplift:.1%}) and \\${uplift_recycle:,.0f} more than "
        f"always-recycle (+{pct_recycle:.1%}).**"
    )

    if greedy["skipped"] > 0:
        st.warning(
            f"⚠️ The greedy heuristic could not assign {greedy['skipped']} packs "
            f"because labor budget ran out. In real operations these packs would "
            f"be deferred to the next day. The MILP allocated all packs within "
            f"the same labor budget."
        )

# Footer
st.divider()
st.caption("CASCADE v0.3 — class project prototype | Streamlit + scikit-learn + PuLP")