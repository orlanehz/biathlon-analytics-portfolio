from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from biathlon.dashboard.common import PROCESSED_DIR, build_athlete_races

st.set_page_config(page_title="Biathlon Analytics", layout="wide")
st.title("Biathlon Analytics Dashboard")
st.caption("MVP portfolio - connecté au pipeline MongoDB Analysis/Results")

fact_path = PROCESSED_DIR / "fact_races.parquet"
if not fact_path.exists():
    st.warning("Aucune donnée traitée trouvée. Lance d'abord: make extract && make build-marts")
    st.stop()

races = pd.read_parquet(fact_path)
athlete_races = build_athlete_races(races)

if "startTime" in athlete_races.columns:
    athlete_races["_sort"] = pd.to_datetime(athlete_races["startTime"], errors="coerce", utc=True)
elif "year" in athlete_races.columns:
    athlete_races["_sort"] = pd.to_datetime(
        athlete_races["year"].astype("string"), format="%Y", errors="coerce", utc=True
    )
else:
    athlete_races["_sort"] = pd.Series(pd.NaT, index=athlete_races.index, dtype="datetime64[ns, UTC]")

preview_cols = [
    c
    for c in [
        "eventId",
        "seasonId",
        "year",
        "startTime",
        "rank",
        "athlete_givenName",
        "athlete_familyName",
        "athlete_nation",
    ]
    if c in athlete_races.columns
]
preview = athlete_races.sort_values("_sort", ascending=False, na_position="last")[preview_cols]

st.subheader("Aperçu athlète-course (plus récent d'abord)")
st.dataframe(preview.head(50), width="stretch")

left, right = st.columns(2)

with left:
    st.subheader("Distribution des positions")
    if athlete_races["rank"].notna().any():
        st.plotly_chart(px.histogram(athlete_races, x="rank", nbins=30))
    else:
        st.info("Rank non disponible")

with right:
    st.subheader("Évolution par eventId")
    if "eventId" in athlete_races.columns and athlete_races["rank"].notna().any():
        agg = athlete_races.groupby("eventId", dropna=False)["rank"].mean().reset_index()
        st.plotly_chart(px.line(agg, x="eventId", y="rank", markers=True))
    else:
        st.info("eventId ou rank non disponible")

st.subheader("Top athlètes (fréquence)")
if athlete_races["athlete_name"].notna().any():
    top = athlete_races["athlete_name"].value_counts().head(15).reset_index()
    top.columns = ["athlete_name", "count"]
    st.plotly_chart(px.bar(top, x="athlete_name", y="count"))
else:
    st.info("Aucune colonne athlète standard trouvée")
