# Decision log

## 001 — Source: aijobs.net salary index (official GitHub snapshot)
- **Why:** largest open salary dataset for data/AI roles (151k rows), CC0, published by the site owner, weekly snapshot on GitHub (stable URL).
- **Trade-off:** self-reported / listing-based, US-heavy (84% of used rows).

## 002 — Remove exact duplicates
- **Context:** 52% of raw rows are identical to another row; no respondent ID.
- **Options:** keep all; drop duplicates; weight.
- **Decision:** drop by default, flag `--keep-duplicates` for comparison.
- **Why:** medians differ by < $2k between the two versions (Entry 96 vs 95k, Mid 131 vs 136k, Senior 164 vs 166k), so dropping is the conservative choice with no effect on conclusions.

## 003 — Compare within groups before comparing groups
- Roles: US companies, senior level only. Countries: senior level only. Remote: within each level, US, 2024–25.
- **Why:** remove composition (mix) effects without a model; the regression then confirms the same picture with all factors at once.

## 004 — Log-salary OLS with robust (HC1) errors
- **Why:** % effects, interpretable, honest intervals; R² ≈ 0.34 — the factors explain a third of the variance, the rest is company, city, skills and negotiation not in the data.

## 005 — Role families by ordered regex
- **Why:** transparent and testable. Order matters ("Machine Learning Engineer" must not fall into "Software"). One bug found: a lookahead sent "Data Scientist" to "Research" — fixed and covered by `test_families.py`.
