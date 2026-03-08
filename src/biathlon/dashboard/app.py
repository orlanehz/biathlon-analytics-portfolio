from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROCESSED_DIR = Path("data/processed")

st.set_page_config(page_title="Biathlon Analytics", layout="wide")
st.title("Biathlon Analytics Dashboard")
st.caption("MVP portfolio - connecté au pipeline MongoDB Analysis/Results")

fact_path = PROCESSED_DIR / "fact_races.parquet"
if not fact_path.exists():
    st.warning("Aucune donnée traitée trouvée. Lance d'abord: make extract && make build-marts")
    st.stop()

df = pd.read_parquet(fact_path)
st.subheader("Aperçu des données courses")
st.dataframe(df.head(30), use_container_width=True)

cols = df.columns.tolist()
rank_col = "rank" if "rank" in cols else None
season_col = "season" if "season" in cols else None
athlete_col = "athlete" if "athlete" in cols else ("name" if "name" in cols else None)

left, right = st.columns(2)

with left:
    st.subheader("Distribution des positions")
    if rank_col:
        fig = px.histogram(df, x=rank_col, nbins=30)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Colonne 'rank' introuvable dans fact_races")

with right:
    st.subheader("Évolution par saison")
    if season_col and rank_col:
        agg = df.groupby(season_col, dropna=False)[rank_col].mean().reset_index()
        fig = px.line(agg, x=season_col, y=rank_col, markers=True)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Colonnes 'season' et/ou 'rank' introuvables")

st.subheader("Top athlètes (fréquence)")
if athlete_col:
    top = df[athlete_col].value_counts().head(15).reset_index()
    top.columns = [athlete_col, "count"]
    fig = px.bar(top, x=athlete_col, y="count")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Aucune colonne athlète standard trouvée (athlete/name)")
