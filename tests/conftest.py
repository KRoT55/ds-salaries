import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def raw():
    """Synthetic survey rows with known structure (tests only): senior = 1.5× entry,
    ML engineers +20%, Germany −40%, ~10% exact duplicates."""
    rng = np.random.default_rng(0)
    n = 3000
    lvl = rng.choice(["EN", "MI", "SE", "EX"], n, p=[.2, .3, .4, .1])
    title = rng.choice(["Data Analyst", "Machine Learning Engineer", "Data Scientist", "Data Engineer"], n)
    loc = rng.choice(["US", "DE"], n, p=[.8, .2])
    base = pd.Series(lvl).map({"EN": 100, "MI": 125, "SE": 150, "EX": 190}).to_numpy() * 1000.0
    base *= np.where(title == "Machine Learning Engineer", 1.2, 1.0)
    base *= np.where(loc == "DE", 0.6, 1.0)
    sal = (base * rng.lognormal(0, 0.15, n)).round()
    df = pd.DataFrame({"work_year": rng.choice([2023, 2024, 2025], n), "experience_level": lvl,
                       "employment_type": "FT", "job_title": title, "salary": sal,
                       "salary_currency": "USD", "salary_in_usd": sal,
                       "employee_residence": loc, "remote_ratio": rng.choice([0, 100], n),
                       "company_location": loc, "company_size": "M"})
    return pd.concat([df, df.sample(300, random_state=1)], ignore_index=True)
