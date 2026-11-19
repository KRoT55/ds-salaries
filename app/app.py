"""Streamlit dashboard: `streamlit run app/app.py`."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ds_salaries import analysis as A  # noqa: E402
from ds_salaries import data, viz  # noqa: E402

st.set_page_config(page_title="ds-salaries · KRoT55", page_icon="💸", layout="wide")
st.markdown("### `krot55@portfolio:~$` ds-salaries")
st.caption("aijobs.net salary index (CC0) · full-time, 2022–2025, exact duplicates removed")


@st.cache_data
def load():
    return data.load()


df = load()
c = st.columns(4)
years = c[0].slider("Years", 2022, 2025, (2024, 2025))
country = c[1].selectbox("Company location", ["US", "All"] + sorted(
    df["company_location"].value_counts().loc[lambda s: s >= 100].index.drop("US")))
levels = c[2].multiselect("Level", list(df["level"].cat.categories), default=["Senior"])
remote = c[3].multiselect("Work", ["On-site", "Remote", "Hybrid"], default=["On-site", "Remote"])

d = df[df.work_year.between(*years) & df.level.isin(levels) & df.remote.isin(remote)]
if country != "All":
    d = d[d.company_location == country]
if len(d) < 30:
    st.warning("Fewer than 30 records match — widen the filters.")
    st.stop()

k = st.columns(3)
k[0].metric("Median salary", f"${d.salary_k.median():.0f}k")
k[1].metric("Middle 50%", f"${d.salary_k.quantile(.25):.0f}k – ${d.salary_k.quantile(.75):.0f}k")
k[2].metric("Records", f"{len(d):,}")

fam = A.medians(d, "family", min_n=20).sort_values("median_k")
st.plotly_chart(viz.family_plotly(fam, f"· {country} · {', '.join(levels)} · {years[0]}–{years[1]}"),
                use_container_width=True)
st.caption("Built by [KRoT55](https://github.com/KRoT55) · charts: pstyle")
