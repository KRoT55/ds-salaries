"""Findings: medians by factor and a log-salary regression for % effects."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from . import config as cfg


def medians(df: pd.DataFrame, by: str | list[str], min_n: int = cfg.MIN_GROUP) -> pd.DataFrame:
    g = df.groupby(by, observed=True)["salary_k"]
    out = pd.DataFrame({"median_k": g.median(), "p25_k": g.quantile(.25),
                        "p75_k": g.quantile(.75), "n": g.size()})
    return out[out["n"] >= min_n]


def seniority(df):           # US only: removes the country mix effect
    return medians(df[df.is_us], "level")


def by_family(df):
    return medians(df[df.is_us & df.level.eq("Senior")], "family").sort_values("median_k")


def by_year_level(df):
    return medians(df[df.is_us], ["work_year", "level"], min_n=50)


def remote_effect(df):
    """Median remote vs on-site within each level (US, 2024–25)."""
    d = df[df.is_us & df.work_year.ge(2024) & df.remote.isin(["Remote", "On-site"])]
    m = medians(d, ["level", "remote"], min_n=100)["median_k"].unstack()
    m["remote_vs_onsite_pct"] = (m["Remote"] / m["On-site"] - 1) * 100
    return m


def by_country(df, top: int = 8):
    d = df[df.level.eq("Senior")]
    m = medians(d, "company_location", min_n=100).sort_values("n", ascending=False).head(top)
    m["vs_us_pct"] = (m["median_k"] / m.loc["US", "median_k"] - 1) * 100
    return m.sort_values("median_k")


def regression(df):
    """OLS on log(salary). exp(coef)-1 = % difference vs the reference group,
    holding the other factors fixed. Countries outside the top 6 → 'Other'."""
    d = df.copy()
    top = d["company_location"].value_counts().head(6).index
    d["country"] = np.where(d["company_location"].isin(top), d["company_location"], "Other")
    d["log_salary"] = np.log(d["salary_in_usd"])
    d["level"] = d["level"].astype(str)
    model = smf.ols("log_salary ~ C(level, Treatment('Mid')) + C(family, Treatment('Data / BI Analyst'))"
                    " + C(remote, Treatment('On-site')) + C(country, Treatment('US'))"
                    " + C(work_year)", data=d).fit(cov_type="HC1")
    ci = model.conf_int()
    rows = []
    for name in model.params.index:
        if name == "Intercept" or "work_year" in name:
            continue
        factor, level = name.split("[T.")
        factor = factor.split("(")[1].split(",")[0].split(")")[0]
        rows.append({"factor": factor, "group": level.rstrip("]"),
                     "effect_pct": (np.exp(model.params[name]) - 1) * 100,
                     "lo_pct": (np.exp(ci.loc[name, 0]) - 1) * 100,
                     "hi_pct": (np.exp(ci.loc[name, 1]) - 1) * 100})
    eff = pd.DataFrame(rows)
    return eff, {"r2": model.rsquared, "n": int(model.nobs)}


def summary(df, raw_rows: int, eff: pd.DataFrame, fit: dict) -> dict:
    sen = seniority(df)["median_k"]
    rem = remote_effect(df)
    ctry = by_country(df)
    fam = by_family(df)["median_k"]
    get = lambda f, g: float(eff[(eff.factor == f) & (eff.group == g)]["effect_pct"].iloc[0])
    return {
        "rows_raw": raw_rows, "rows_used": int(len(df)),
        "years": f"{df.work_year.min()}–{df.work_year.max()}",
        "us_share_pct": round(float(df.is_us.mean() * 100), 1),
        "median_all_k": round(float(df.salary_k.median()), 1),
        "median_us_senior_k": round(float(sen.get("Senior", np.nan)), 1),
        "entry_to_senior_x": round(float(sen["Senior"] / sen["Entry"]), 2),
        "top_family": fam.idxmax(), "top_family_k": round(float(fam.max()), 1),
        "bottom_family": fam.idxmin(), "bottom_family_k": round(float(fam.min()), 1),
        "remote_vs_onsite_senior_pct": round(float(rem.loc["Senior", "remote_vs_onsite_pct"]), 1),
        "model_senior_vs_mid_pct": round(get("level", "Senior"), 1),
        "model_remote_pct": round(get("remote", "Remote"), 1),
        "lowest_country": ctry.index[0], "lowest_country_vs_us_pct": round(float(ctry.iloc[0]["vs_us_pct"]), 1),
        "r2": round(fit["r2"], 3), "model_n": fit["n"],
    }
