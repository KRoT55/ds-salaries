import pytest

from ds_salaries import analysis as A
from ds_salaries import data


def test_clean_dedupes_and_labels(raw):
    df = data.clean(raw)
    assert len(df) == len(raw.drop_duplicates())
    assert set(df["level"].cat.categories) == {"Entry", "Mid", "Senior", "Executive"}
    assert df["salary_k"].between(15, 800).all()
    assert len(data.clean(raw, dedupe=False)) == len(raw)


def test_seniority_order(raw):
    m = A.seniority(data.clean(raw))["median_k"]
    assert m["Entry"] < m["Mid"] < m["Senior"] < m["Executive"]


def test_regression_recovers_known_effects(raw):
    eff, fit = A.regression(data.clean(raw))
    get = lambda f, g: eff[(eff.factor == f) & (eff.group == g)]["effect_pct"].iloc[0]
    assert get("level", "Senior") == pytest.approx(20, abs=4)        # 150 vs 125
    assert get("family", "ML / AI Engineer") == pytest.approx(20, abs=4)
    assert get("country", "DE") == pytest.approx(-40, abs=4)
    assert fit["r2"] > 0.5


def test_summary_keys(raw):
    df = data.clean(raw)
    eff, fit = A.regression(df)
    s = A.summary(df, len(raw), eff, fit)
    assert s["top_family"] == "ML / AI Engineer"
    assert s["rows_used"] < s["rows_raw"]
