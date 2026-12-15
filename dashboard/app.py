"""Streamlit dashboard for the Santa 2026 program portfolio."""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "reports" / "processed"

st.set_page_config(page_title="Santa 2026 Program Intelligence", page_icon="🎅", layout="wide")
st.title("Santa 2026 Program Intelligence Platform")
st.caption("Portfolio analytics for serialized Elf Calculator programs")

metrics_path = DATA / "program_metrics.csv"
operators_path = DATA / "operator_usage.csv"
summary_path = DATA / "pipeline_summary.json"
if not all(p.exists() for p in [metrics_path, operators_path, summary_path]):
    st.error("Processed files are missing. Run `python -m santa_portfolio.pipeline` from the repository root first.")
    st.stop()

metrics = pd.read_csv(metrics_path)
operators = pd.read_csv(operators_path)
summary = json.loads(summary_path.read_text(encoding="utf-8"))

col1, col2, col3, col4 = st.columns(4)
col1.metric("Programs", f"{summary['input_rows']:,}")
col2.metric("Total instructions", f"{summary['total_instructions']:,}")
col3.metric("Average instructions", f"{summary['mean_instructions_per_program']:.2f}")
col4.metric("Structural pass rate", f"{summary['structurally_valid_programs'] / max(summary['input_rows'], 1):.1%}")

st.info("Structural checks are not proof of full puzzle correctness. Semantic replay requires the official `puzzles.csv` file.")

left, right = st.columns(2)
with left:
    st.subheader("Instruction count distribution")
    fig = px.histogram(metrics, x="instruction_count", nbins=25, marginal="box")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Arithmetic operator mix")
    fig = px.bar(operators, x="operator", y="operation_count", text="share_pct", labels={"share_pct": "Share (%)"})
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Register footprint")
    fig = px.histogram(metrics, x="registers_touched", nbins=24)
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Instruction count vs registers used")
    fig = px.scatter(metrics, x="registers_touched", y="instruction_count", hover_name="id")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Longest programs")
st.dataframe(metrics.nlargest(15, "instruction_count")[["id", "instruction_count", "registers_touched", "in_place_write_instructions", "add_count", "subtract_count", "multiply_count", "divide_count"]], use_container_width=True, hide_index=True)

st.subheader("Filter program records")
max_steps = int(metrics["instruction_count"].max())
min_steps = int(metrics["instruction_count"].min())
selected_range = st.slider("Instruction count range", min_steps, max_steps, (min_steps, max_steps))
filtered = metrics[metrics["instruction_count"].between(*selected_range)]
st.caption(f"Showing {len(filtered):,} of {len(metrics):,} programs")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.download_button("Download filtered metrics CSV", filtered.to_csv(index=False), file_name="filtered_program_metrics.csv", mime="text/csv")
