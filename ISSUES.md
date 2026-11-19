# ds-salaries — issues

| # | Status | Problem | Next action |
|---|---|---|---|
| 1 | open | No animated cover: `pstyle` animates lines only, and yearly lines have just 3 points. Cover is a static PNG. | Add `pstyle.animate_bars` (bars grow segment by segment) and use it for the cover. |
| 2 | open | Forest plot (`effects.png`) is dense: 17 rows in a 16:9 card, labels at 8.5 pt. | Taller figure (16:10) or split into two charts (level+role / remote+country). |
| 3 | open | 84% of data is US; non-US countries have 100–1 200 senior rows each. | State in README (done); optionally add bootstrap CIs for country medians. |
| 4 | open | "Other" role family is 8% of rows (Associate, Consultant, Data Specialist…). | Review top 30 "Other" titles; add rules where obvious. |
| 5 | open | No live demo; CI/Cloud need `KRoT55/pstyle` published. | Same as weather-dashboard #3. |
| 6 | open | Snapshot ends March 2026 (repo note: newer data moved to foorilla API). | Optional: add 2026 listings from the API as a comparison. |
| 7 | done | Regex bug: "Data Scientist" was classified as Research. | Fixed, tested. |
| 8 | done | statsmodels formula clashed with `config as C` import (patsy `C()`). | Renamed import to `cfg`. |
