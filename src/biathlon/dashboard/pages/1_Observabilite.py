from __future__ import annotations

import pandas as pd
import streamlit as st

from biathlon.dashboard.common import PROCESSED_DIR, RAW_DIR, sample_json_array

st.set_page_config(page_title="Observabilité", layout="wide")
st.title("Observabilité")

st.subheader("Raw collections: colonnes détectées (échantillon)")
for db_name in ["analysis", "results"]:
    st.markdown(f"**{db_name.capitalize()}**")
    for path in sorted((RAW_DIR / db_name).glob("*.json")):
        docs = sample_json_array(path, limit=50)
        cols = sorted(pd.json_normalize(docs).columns.tolist()) if docs else []
        with st.expander(f"{path.stem} ({len(cols)} colonnes)"):
            st.dataframe(pd.DataFrame({"column": cols}), width="stretch")

st.subheader("Processed marts: colonnes")
for path in sorted(PROCESSED_DIR.glob("*.parquet")):
    try:
        cols = sorted(pd.read_parquet(path).columns.tolist())
    except Exception as exc:  # noqa: BLE001
        cols = [f"Erreur: {exc}"]
    with st.expander(f"{path.name} ({len(cols)} colonnes)"):
        st.dataframe(pd.DataFrame({"column": cols}), width="stretch")
