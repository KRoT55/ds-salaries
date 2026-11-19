"""All project charts through pstyle (KRoT55 Terminal style)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.patches import Rectangle

import pstyle
from pstyle import palette as P

from . import config as cfg

PROJECT = "ds-salaries"
SRC = "aijobs.net salary index, CC0"


def _hbars(ax, labels, values, color=None, fmt="${:.0f}k", seg=None, highlight=None,
           lo=None, hi=None):
    """Horizontal segmented 'meter' bars, optional IQR whiskers and one highlighted row."""
    n = len(values)
    vmax = max(values if hi is None else hi) * 1.12
    seg = seg or vmax / 24
    for i, v in enumerate(values):
        c = P.SERIES[1] if highlight is not None and labels[i] == highlight else (color or P.SERIES[0])
        k = 0
        while k < v / seg:
            w = seg * 0.74 * min(1, v / seg - k)
            ax.add_patch(Rectangle((k * seg, i - 0.3), w, 0.6, color=c,
                                   alpha=0.55 + 0.45 * k * seg / vmax, zorder=3))
            k += 1
        if lo is not None:
            ax.plot([lo[i], hi[i]], [i, i], color=P.INK2, lw=1.2, zorder=4)
            ax.plot([lo[i]] * 2, [i - .12, i + .12], color=P.INK2, lw=1.2, zorder=4)
            ax.plot([hi[i]] * 2, [i - .12, i + .12], color=P.INK2, lw=1.2, zorder=4)
        x_lab = (hi[i] if hi is not None else v) + vmax * 0.012
        ax.text(x_lab, i, fmt.format(v), va="center", fontsize=10, fontweight="bold",
                color=P.INK, family=P.FONT)
    ax.set_yticks(range(n), labels)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_xlim(0, vmax * 1.08)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)


def families_png(fam: pd.DataFrame, s: dict, path: Path) -> Path:
    fig, ax = pstyle.figure("Who earns most in data & AI",
                            "median salary, senior level, US companies · whiskers = p25–p75",
                            source=SRC, project=PROJECT,
                            kpis=[(f"${s['top_family_k']:.0f}k", s["top_family"].split(" /")[0]),
                                  (f"{s['entry_to_senior_x']:.1f}x", "entry→senior")],
                            command="python -m ds_salaries --by family", rect=pstyle.plot_rect(left=0.13, right=0.04))
    _hbars(ax, list(fam.index), fam["median_k"].tolist(), highlight=fam.index[-1],
           lo=fam["p25_k"].tolist(), hi=fam["p75_k"].tolist())
    ax.set_xlabel("USD thousands per year")
    pstyle.save(fig, path)
    return path


def seniority_png(sen: pd.DataFrame, s: dict, path: Path) -> Path:
    fig, ax = pstyle.figure("Seniority pays — up to a point",
                            "median salary by level, US companies · whiskers = p25–p75",
                            source=SRC, project=PROJECT,
                            kpis=[(f"${s['median_us_senior_k']:.0f}k", "senior median")],
                            command="python -m ds_salaries --by level")
    pstyle.bars(ax, list(sen.index.astype(str)), sen["median_k"].round(0).tolist(),
                show_values=False)
    x = np.arange(len(sen))
    ax.errorbar(x, sen["median_k"], yerr=[sen["median_k"] - sen["p25_k"], sen["p75_k"] - sen["median_k"]],
                fmt="none", ecolor=P.INK2, elinewidth=1.2, capsize=6, zorder=5)
    for xi, (m, hi) in enumerate(zip(sen["median_k"], sen["p75_k"])):
        ax.text(xi, hi + 6, f"${m:.0f}k", ha="center", va="bottom", fontsize=10.5,
                fontweight="bold", color=P.INK, family=P.FONT)
    ax.set_ylim(0, sen["p75_k"].max() * 1.18)
    ax.set_ylabel("USD thousands")
    pstyle.save(fig, path)
    return path


def effects_png(eff: pd.DataFrame, s: dict, path: Path) -> Path:
    """Forest plot: % salary difference vs reference, other factors held fixed."""
    names = {"level": "level vs Mid", "family": "role vs Analyst", "remote": "work vs On-site",
             "country": "country vs US"}
    order = ["level", "family", "remote", "country"]
    eff = eff.copy()
    eff["rank"] = eff["factor"].map(order.index)
    eff = eff.sort_values(["rank", "effect_pct"], ascending=[False, True]).reset_index(drop=True)
    fig, ax = pstyle.figure("What moves a salary",
                            f"log-salary regression · % vs reference group · 95% CI · "
                            f"n={s['model_n']:,} · R²={s['r2']:.2f}",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{s['model_senior_vs_mid_pct']:+.0f}%", "senior vs mid"),
                                  (f"{s['model_remote_pct']:+.1f}%", "remote")],
                            command="python -m ds_salaries --model",
                            rect=pstyle.plot_rect(left=0.16, right=0.05))
    # one empty slot between factor groups for the group header
    y, pos, prev = [], 0.0, None
    for f in eff["factor"]:
        if prev is not None and f != prev:
            pos += 1.0
        y.append(pos)
        pos += 1.0
        prev = f
    y = np.array(y)
    colors = [P.SERIES[order.index(f)] for f in eff["factor"]]
    ax.axvline(0, color=P.INK2, lw=1)
    ax.hlines(y, eff["lo_pct"], eff["hi_pct"], colors=colors, lw=2.5, zorder=3)
    ax.scatter(eff["effect_pct"], y, color=colors, s=55, edgecolor=P.SURFACE, linewidth=2, zorder=4)
    for i, (v, hi) in enumerate(zip(eff["effect_pct"], eff["hi_pct"])):
        ax.text(max(hi, v) + 2, y[i], f"{v:+.0f}%", va="center", fontsize=9,
                color=P.INK, family=P.FONT, fontweight="bold")
    ax.set_yticks(y, list(eff["group"]))
    ax.tick_params(axis="y", labelsize=8.5)
    for i, f in enumerate(eff["factor"]):
        if i == len(eff) - 1 or eff["factor"].iloc[i + 1] != f:
            ax.text(-0.01, y[i] + 1.0, f"# {names[f]}", transform=ax.get_yaxis_transform(),
                    ha="right", va="center", fontsize=8.5, color=P.NEON, family=P.FONT)
    ax.set_ylim(-0.7, y.max() + 1.6)
    ax.set_xlabel("% salary difference")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    pstyle.save(fig, path)
    return path


def countries_png(ctry: pd.DataFrame, s: dict, path: Path) -> Path:
    fig, ax = pstyle.figure("Same level, different country",
                            "median senior salary by company location, USD",
                            source=SRC, project=PROJECT,
                            kpis=[(f"{s['lowest_country_vs_us_pct']:+.0f}%", f"{s['lowest_country']} vs US")],
                            command="python -m ds_salaries --by country", rect=pstyle.plot_rect(left=0.03, right=0.04))
    _hbars(ax, list(ctry.index), ctry["median_k"].tolist(), highlight="US")
    ax.set_xlabel("USD thousands per year")
    pstyle.save(fig, path)
    return path


def trend_png(yl: pd.DataFrame, path: Path) -> Path:
    t = yl["median_k"].unstack().loc[2023:]
    fig, ax = pstyle.figure("Salaries have flattened since 2024",
                            "median by level and year, US companies", source=SRC, project=PROJECT,
                            command="python -m ds_salaries --by year")
    for lvl in t.columns:
        ax.plot(t.index, t[lvl], label=str(lvl), marker="o", ms=6)
    ax.set_xlim(t.index.min() - 0.1, t.index.max() + 0.45)
    pstyle.glow(ax)
    pstyle.label_ends(ax, fmt="${:.0f}k")
    ax.set_xticks(t.index, [str(y) for y in t.index])
    ax.set_ylabel("USD thousands")
    pstyle.save(fig, path)
    return path


def family_plotly(fam: pd.DataFrame, title_suffix: str = "") -> go.Figure:
    pstyle.use()
    fig = go.Figure(go.Bar(x=fam["median_k"], y=fam.index, orientation="h",
                           marker_color=P.SERIES[0],
                           error_x=dict(type="data", symmetric=False,
                                        array=fam["p75_k"] - fam["median_k"],
                                        arrayminus=fam["median_k"] - fam["p25_k"],
                                        color=P.INK2),
                           customdata=fam["n"],
                           hovertemplate="%{y}: $%{x:.0f}k · n=%{customdata}<extra></extra>"))
    pstyle.brand(fig, "Median salary by role", f"USD thousands · whiskers p25–p75 {title_suffix}",
                 source=SRC, project=PROJECT, command="streamlit run app/app.py")
    fig.update_layout(margin=dict(l=190))
    return fig
