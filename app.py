import random
import importlib
import streamlit as st
import pandas as pd
import plotly.express as px
import sorting_algorithms
from algorithm_advisor import recommend as recommend_algorithm

# Explicitly reload the local algorithm module so hosted reruns cannot keep a
# stale cached SORTS dictionary after a GitHub deployment.
sorting_algorithms = importlib.reload(sorting_algorithms)
SORTS = sorting_algorithms.SORTS
make_steps = sorting_algorithms.make_steps

st.set_page_config(page_title="Algorithm Simulation Lab", page_icon="🧭", layout="wide")
st.title("🧭 Algorithm Simulation Lab")
st.caption("An interactive algorithm-learning simulator with step-by-step state, comparisons, and complexity explanations.")
st.caption("Algorithms: Bubble, Selection, Insertion, Merge, Quick, Heap, and Tim Sort (educational trace). Build 2026.12.18")

with st.sidebar:
    st.header("Simulation setup")
    algorithm = st.selectbox("Algorithm", list(SORTS))
    source = st.radio("Input values", ["Generate random array", "Enter values"])
    if source == "Generate random array":
        n = st.slider("Array length", 5, 25, 10)
        seed = st.number_input("Random seed", 0, 9999, 18)
        rng = random.Random(int(seed))
        values = [rng.randint(1, 99) for _ in range(n)]
    else:
        raw = st.text_input("Comma-separated integers", "8, 3, 7, 1, 9, 2")
        try:
            values = [int(x.strip()) for x in raw.split(",") if x.strip()]
            if not 2 <= len(values) <= 25:
                st.error("Enter between 2 and 25 integers.")
                st.stop()
        except ValueError:
            st.error("Use integers separated by commas.")
            st.stop()

steps = make_steps(values, algorithm)
meta = SORTS[algorithm]
best_case = "O(n²)" if algorithm == "Selection Sort" else meta["best"]
st.subheader(algorithm)
st.write(meta["idea"])
a, b, c, d = st.columns(4)
a.metric("Input length", len(values))
b.metric("Recorded steps", len(steps))
c.metric("Time (average)", meta["average"])
d.metric("Extra space", meta["space"])
step_no = st.slider("Move through the simulation", 0, len(steps) - 1, 0)
step = steps[step_no]
st.info(f"Step {step_no + 1}/{len(steps)} — {step['message']}")
chart = pd.DataFrame({
    "Position": list(range(len(step["array"]))),
    "Value": step["array"],
    "State": ["Active" if i in step["active"] else "Other" for i in range(len(step["array"]))],
})
st.plotly_chart(
    px.bar(chart, x="Position", y="Value", color="State", text="Value", title="Array state at selected step"),
    use_container_width=True,
)
x, y = st.columns(2)
x.metric("Comparisons so far", step["comparisons"])
y.metric("Writes / moves so far", step["writes"])
st.subheader(f"{algorithm} — complexity and learning notes")
st.markdown(f"**Selected algorithm:** {algorithm}")
st.markdown(
    f"- **Best case:** {best_case}\n"
    f"- **Average case:** {meta['average']}\n"
    f"- **Worst case:** {meta['worst']}\n"
    f"- **Auxiliary space:** {meta['space']}\n"
    f"- **How it works:** {meta['idea']}"
)
if algorithm == "Tim Sort":
    st.info("This is a simplified educational Tim Sort trace (short insertion-sorted runs followed by merging), not a line-by-line trace of CPython's production Timsort.")
st.warning("Recorded operations are a teaching trace for this implementation; timing and counts can vary between implementations.")
trace = pd.DataFrame([
    {"step": i + 1, "message": s["message"], "array_state": str(s["array"]),
     "comparisons": s["comparisons"], "writes": s["writes"]}
    for i, s in enumerate(steps)
])
st.download_button("Download full simulation trace (CSV)", trace.to_csv(index=False).encode(), "algorithm_trace.csv", "text/csv")
st.subheader("Compare sorting algorithms on the same input")
comparison = []
for name in SORTS:
    run = make_steps(values, name)
    last = run[-1]
    comparison.append({
        "Algorithm": name, "Best case": SORTS[name]["best"],
        "Average case": SORTS[name]["average"], "Worst case": SORTS[name]["worst"],
        "Comparisons": last["comparisons"], "Writes / moves": last["writes"],
        "Sorted correctly": last["array"] == sorted(values),
    })
st.dataframe(pd.DataFrame(comparison), use_container_width=True)

st.divider()
st.header("🤖 ML-Based Algorithm Advisor")
st.write(
    "Get a data-driven recommendation based on the input's size, ordering pattern, "
    "number of distinct values, and the operation traces measured by this simulator."
)
st.caption(
    "Model note: this experimental Random Forest is trained on synthetic teaching examples. "
    "Its score is not a calibrated probability, and operation counts are not the same as real-world runtime."
)
constraint_col1, constraint_col2 = st.columns(2)
with constraint_col1:
    require_stability = st.checkbox("Stability is required", value=False,
                                    help="Prefer algorithms that preserve the relative order of equal values.")
with constraint_col2:
    limit_memory = st.checkbox("Prefer in-place / low extra memory", value=False,
                               help="Exclude algorithms that normally require O(n) auxiliary storage.")
if st.button("Analyze input and recommend an algorithm", type="primary"):
    with st.spinner("Analyzing input profile and measuring algorithm traces..."):
        advice = recommend_algorithm(
            values,
            require_stability=require_stability,
            limit_memory=limit_memory,
        )
    st.success(f"Recommended algorithm: {advice['recommendation']}")
    score_text = f"{advice['model_score']:.0%}" if advice["model_score"] > 0 else "No learned class score; selected using measured eligible operations"
    st.caption(f"Model score: {score_text}. This is a model ranking score, not a guarantee of fastest real-world runtime.")
    features = advice["features"]
    f1, f2, f3, f4 = st.columns(4)
    f1.metric("Input size", features["length"])
    f2.metric("Already ordered pairs", f"{features['ordered_pairs']:.0%}")
    f3.metric("Unique-value ratio", f"{features['unique_ratio']:.0%}")
    f4.metric("Adjacent runs / size", f"{features['adjacent_runs']:.0%}")
    actual = advice["measurements"]
    eligible = actual[actual["Algorithm"].isin(advice["allowed_algorithms"])]
    if not eligible.empty:
        st.info(
            f"On this exact input, the lowest measured teaching-operation count among the allowed algorithms is "
            f"**{eligible.iloc[0]['Algorithm']}** ({int(eligible.iloc[0]['Total teaching operations'])} operations). "
            "The ML recommendation is a prediction; this exact-input measurement is shown separately for transparency."
        )
    st.subheader("Measured results for this exact input")
    st.dataframe(actual, use_container_width=True, hide_index=True)
    st.download_button(
        "Download advisor analysis (CSV)",
        actual.to_csv(index=False).encode("utf-8"),
        "algorithm_advisor_analysis.csv",
        "text/csv",
    )

st.caption("Educational project: the sorting engine reports implementation-specific teaching traces, not universal benchmark timings.")
