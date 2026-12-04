import streamlit as st

st.set_page_config(page_title="AMR-Insight", page_icon="🧬", layout="wide")
st.title("🧬 AMR-Insight")
st.caption("Big Data Analytics for Antimicrobial Resistance Gene Surveillance")
st.info("Dashboard foundation is ready. Once the NCBI export is inspected and processed, we will connect the validated Parquet outputs.")
st.subheader("Planned analytical modules")
cols = st.columns(4)
for col, label in zip(cols, ["Dataset overview", "Gene frequencies", "Species patterns", "Gene co-occurrence"]):
    col.metric(label, "Pending data")
