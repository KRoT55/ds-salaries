"""Entry point: python -m ds_salaries  -> figures, CSV tables, summary.json, README results."""
from __future__ import annotations

import json

import pandas as pd

from . import analysis as A
from . import config as cfg
from . import data, viz


def update_readme(s: dict) -> None:
    readme = cfg.ROOT / "README.md"
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    text = readme.read_text(encoding="utf-8") if readme.exists() else ""
    if start not in text:
        return
    lines = [
        start,
        f"*{s['rows_used']:,} distinct full-time records, {s['years']} "
        f"(from {s['rows_raw']:,} raw rows; {s['us_share_pct']}% at US companies).*",
        "",
        "| Finding | Number |", "|---|---:|",
        f"| Median salary, all records | **${s['median_all_k']:.0f}k** |",
        f"| Senior / entry median ratio (US) | **{s['entry_to_senior_x']}×** |",
        f"| Best-paid role family (senior, US) | **{s['top_family']}** — ${s['top_family_k']:.0f}k |",
        f"| Lowest-paid role family (senior, US) | {s['bottom_family']} — ${s['bottom_family_k']:.0f}k |",
        f"| Senior vs mid, all else equal | **{s['model_senior_vs_mid_pct']:+.0f}%** |",
        f"| Remote vs on-site, all else equal | **{s['model_remote_pct']:+.1f}%** |",
        f"| Lowest top-8 country vs US (senior) | {s['lowest_country']} {s['lowest_country_vs_us_pct']:+.0f}% |",
        f"| Regression fit | R² = {s['r2']}, n = {s['model_n']:,} |",
        "",
        "![what moves a salary](reports/figures/effects.png)",
        "![seniority](reports/figures/seniority.png)",
        "![countries](reports/figures/countries.png)",
        "![trend](reports/figures/trend.png)",
        end,
    ]
    a, b = text.index(start), text.index(end) + len(end)
    readme.write_text(text[:a] + "\n".join(lines) + text[b:], encoding="utf-8")


def main(argv=None) -> None:
    import argparse
    ap = argparse.ArgumentParser(prog="ds_salaries")
    ap.add_argument("--keep-duplicates", action="store_true")
    ap.add_argument("--no-readme", action="store_true")
    a = ap.parse_args(argv)

    data.download()
    raw = pd.read_csv(cfg.RAW_FILE)
    df = data.clean(raw, dedupe=not a.keep_duplicates)
    eff, fit = A.regression(df)
    s = A.summary(df, len(raw), eff, fit)

    fam, sen, ctry = A.by_family(df), A.seniority(df), A.by_country(df)
    f = cfg.FIGURES
    viz.families_png(fam, s, f / "cover.png")
    viz.seniority_png(sen, s, f / "seniority.png")
    viz.effects_png(eff, s, f / "effects.png")
    viz.countries_png(ctry, s, f / "countries.png")
    viz.trend_png(A.by_year_level(df), f / "trend.png")

    for name, t in {"by_family": fam, "by_level": sen, "by_country": ctry,
                    "remote_effect": A.remote_effect(df), "regression_effects": eff}.items():
        t.round(2).to_csv(cfg.REPORTS / f"{name}.csv")
    (cfg.REPORTS / "summary.json").write_text(json.dumps(s, indent=2, default=float),
                                              encoding="utf-8")
    if not a.no_readme:
        update_readme(s)
    for k, v in s.items():
        print(f"{k:<32} {v}")


if __name__ == "__main__":
    main()
