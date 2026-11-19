<p align="center"><img src="reports/figures/cover.png" width="100%" alt="ds-salaries cover: median salary by role family"></p>

# ds-salaries

> What actually moves a data or AI salary — role, seniority, remote work or country?
> 70 890 real salary records, every finding backed by a chart and a number.

![python](https://img.shields.io/badge/python-3.10+-0aac23?style=flat-square&labelColor=07110a) ![tests](https://img.shields.io/badge/tests-18_passing-0aac23?style=flat-square&labelColor=07110a) ![data](https://img.shields.io/badge/data-CC0-0aac23?style=flat-square&labelColor=07110a) ![portfolio](https://img.shields.io/badge/%3EK55-portfolio-39ff88?style=flat-square&labelColor=07110a)

**Live demo:** _coming soon_ · **Part of:** [KRoT55 portfolio](https://github.com/KRoT55) · **Known issues:** [ISSUES.md](ISSUES.md)

---

## 🎯 Goal
Salary tables online mix countries, seniority and job titles, so "the average data scientist earns X"
says little. This project separates the factors: how much is seniority worth, which role families pay
more **at the same level**, whether remote work costs money, and how far other countries sit from the US.

## 🧩 Task
- **Input:** the aijobs.net global salary index (one row per reported salary).
- **Output:** a set of findings with charts, a regression that isolates each factor, and an interactive dashboard.
- **Success metric:** each claim is reproducible from raw data in one command; the regression recovers
  known effects on synthetic data (tested).

## 📦 Data
| Source | Rows | Period | License |
|---|---|---|---|
| [aijobs.net salary index](https://aijobs.net/salaries/) ([GitHub snapshot](https://github.com/foorilla/ai-jobs-net-salaries)) | 151 445 raw → 70 890 used | 2022–2025 | CC0 |

Cleaning: full-time only; 2022–2025 (earlier years have < 250 rows); salaries $15k–$800k;
**exact duplicate rows removed** (52% of the raw file — see *Why this way*); ~420 free-text job titles
mapped to 8 role families with ordered regex rules (`families.py`, tested).

Caveat: 84% of records are from US companies, so global numbers lean American — that's why role and
seniority comparisons are made **within the US**, and countries are compared at the **same (senior) level**.

## 🛠 Implementation
```
salaries.csv ─► clean (FT, years, range, dedupe) ─► role families
                    │
        ┌───────────┼──────────────────────────┬─────────────────────┐
   medians by level / family / country     OLS on log(salary)      Streamlit
   (US or senior-only to avoid mix effects)  % effect + 95% CI     dashboard
        └───────────┴────────── pstyle charts, CSV tables, summary.json, README table
```

| Module | Responsibility |
|---|---|
| `data.py` | download from GitHub, clean, dedupe, labels |
| `families.py` | job title → role family (first matching rule wins) |
| `analysis.py` | medians with p25/p75, remote effect within level, country gap, regression |
| `viz.py` | segmented "meter" bars, forest plot of effects, trends — via [pstyle](https://github.com/KRoT55/pstyle) |
| `pipeline.py` | `python -m ds_salaries` → figures, CSV, `summary.json`, this README's results |
| `app/app.py` | dashboard: filter years, country, level, work mode |

## 🤔 Why this way
| Decision | Alternatives | Why |
|---|---|---|
| Medians + p25–p75 | means ± SD | salaries are right-skewed; a few $500k+ rows pull means up |
| Compare roles within US seniors | all rows | otherwise "ML engineers earn more" partly means "ML engineers are more often senior and American" |
| OLS on log(salary) with HC1 errors | raw salary, tree models | coefficients read directly as % differences, honest CIs under unequal variance; the goal is explanation, not prediction |
| Drop exact duplicates | keep all rows | no respondent ID; half the file is identical copies. Medians move < $2k either way (`--keep-duplicates` to check), so the conservative choice costs nothing |
| Regex role families | embeddings / clustering | 420 titles, transparent rules, every mapping testable |

Full log: [docs/DECISIONS.md](docs/DECISIONS.md).

## 📊 Results
Filled in automatically by `python -m ds_salaries`:

<!-- results:start -->
*70,890 distinct full-time records, 2022–2025 (from 151,445 raw rows; 83.9% at US companies).*

| Finding | Number |
|---|---:|
| Median salary, all records | **$140k** |
| Senior / entry median ratio (US) | **1.71×** |
| Best-paid role family (senior, US) | **ML / AI Engineer** — $193k |
| Lowest-paid role family (senior, US) | Data / BI Analyst — $122k |
| Senior vs mid, all else equal | **+23%** |
| Remote vs on-site, all else equal | **-1.6%** |
| Lowest top-8 country vs US (senior) | LT -62% |
| Regression fit | R² = 0.34, n = 70,890 |

![what moves a salary](reports/figures/effects.png)
![seniority](reports/figures/seniority.png)
![countries](reports/figures/countries.png)
![trend](reports/figures/trend.png)
<!-- results:end -->

## 🚀 Run it
```bash
git clone https://github.com/KRoT55/ds-salaries && cd ds-salaries
python -m venv .venv && .venv\Scripts\activate     # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
python -m ds_salaries          # downloads 8 MB once, writes reports/ and updates this README
streamlit run app/app.py
pytest -q                      # 18 tests, synthetic data, no network
```

## 🔭 Next steps
- Deploy the dashboard; add a "where do I stand?" box (your role, level, country → percentile).
- Use the newer foorilla job-listing API for 2026 data and compare surveys vs listings.
- Quantile regression: does seniority pay more at the top of the distribution than at the median?

## 💡 What I learned
- Half of a popular open dataset can be exact duplicates — always check before averaging.
- Mix effects are everywhere: compare like with like before naming a "highest paid role".
- A log model turns "+$30k" into "+23%", which transfers across countries and levels.

---
<sub>Charts styled with [pstyle](https://github.com/KRoT55/pstyle) · data: aijobs.net, CC0 · built by <a href="https://github.com/KRoT55">KRoT55</a></sub>
