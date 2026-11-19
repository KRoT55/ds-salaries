"""Download and clean the salary index: raw -> processed."""
from __future__ import annotations

import pandas as pd
import requests

from . import config as C
from .families import family


def download(force: bool = False) -> None:
    if C.RAW_FILE.exists() and not force:
        return
    r = requests.get(C.SOURCE_URL, timeout=120)
    r.raise_for_status()
    C.RAW_FILE.write_bytes(r.content)


def clean(raw: pd.DataFrame, dedupe: bool = True) -> pd.DataFrame:
    """Full-time rows in YEARS, readable labels, role family, log salary.

    dedupe=True drops exact duplicate rows. The index has no respondent id and
    ~half of all rows are exact copies (mostly 2024–25 listing-based entries),
    so the conservative default counts each distinct row once (see DECISIONS 002).
    """
    df = raw.copy()
    if dedupe:
        df = df.drop_duplicates()
    df = df[(df["employment_type"] == "FT") & df["work_year"].between(*C.YEARS)]
    df = df[df["salary_in_usd"].between(15_000, 800_000)]
    df["level"] = pd.Categorical(df["experience_level"].map(C.LEVELS),
                                 categories=list(C.LEVELS.values()), ordered=True)
    df["remote"] = df["remote_ratio"].map(C.REMOTE)
    df["family"] = df["job_title"].map(family)
    df["is_us"] = df["company_location"].eq("US")
    df["salary_k"] = df["salary_in_usd"] / 1000
    return df.reset_index(drop=True)


def load(dedupe: bool = True) -> pd.DataFrame:
    download()
    return clean(pd.read_csv(C.RAW_FILE), dedupe=dedupe)
