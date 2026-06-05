from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from config import (
    CATEGORICAL_FEATURES,
    FALL_OUTCOMES,
    JUMP_RACE_TYPES,
    LEAKAGE_COLUMNS,
    NUMERIC_FEATURES,
)


def read_runner_table(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Runner data not found: {path}")
    if path.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
        return pd.read_excel(path)
    return pd.read_csv(path, low_memory=False)


def clean_grief(value: object) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return ""
    return str(value).strip().lower()


def norm_date(value: object) -> str:
    if value is None or value == "":
        return ""
    try:
        return pd.to_datetime(value).date().isoformat()
    except Exception:
        return str(value)[:10]


def norm_text(value: object) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return ""
    return re.sub(r"[^a-z0-9]+", "", str(value).lower())


def make_race_key(row: pd.Series) -> str:
    date = row.get("date", row.get("DateMeeting", row.get("Date", "")))
    course = row.get("RaceCourseName", row.get("Course", row.get("Venue", "")))
    time = row.get("race_time", row.get("RaceTime", row.get("Time", "")))
    return "|".join([norm_date(date), norm_text(course), str(time)[:5]])


def previous_form_features(value: object) -> dict[str, float]:
    text = "" if value is None else str(value).upper()
    digits = [int(ch) for ch in text if ch.isdigit()]
    return {
        "prevform_len": float(len(text.strip())),
        "prevform_F": float(text.count("F")),
        "prevform_U": float(text.count("U")),
        "prevform_P": float(text.count("P")),
        "prevform_R": float(text.count("R")),
        "prevform_0": float(text.count("0")),
        "prevform_digit_mean": float(np.mean(digits)) if digits else np.nan,
    }


def add_targets_and_keys(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    if "place_grief" not in df.columns:
        source = "Place\\Grief" if "Place\\Grief" in df.columns else None
        if source:
            df["place_grief"] = df[source].map(clean_grief)
        else:
            df["place_grief"] = ""

    if "target_fall" not in df.columns:
        df["target_fall"] = df["place_grief"].map(lambda x: int(clean_grief(x) in FALL_OUTCOMES))

    if "year" not in df.columns:
        source = "date" if "date" in df.columns else "DateMeeting"
        df["year"] = pd.to_datetime(df[source], errors="coerce").dt.year

    if "race_key" not in df.columns:
        df["race_key"] = df.apply(make_race_key, axis=1)

    if "PreviousForm" in df.columns:
        form_df = pd.DataFrame([previous_form_features(v) for v in df["PreviousForm"]], index=df.index)
        for col in form_df.columns:
            if col not in df.columns:
                df[col] = form_df[col]

    for col in NUMERIC_FEATURES:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    for col in CATEGORICAL_FEATURES:
        if col in df.columns:
            df[col] = df[col].fillna("MISSING").astype(str)

    return df


def select_jump_races(df: pd.DataFrame) -> pd.DataFrame:
    if "RaceType" not in df.columns:
        return df.copy()
    return df[df["RaceType"].isin(JUMP_RACE_TYPES)].copy()


def available_features(df: pd.DataFrame) -> tuple[list[str], list[str]]:
    numeric = [c for c in NUMERIC_FEATURES if c in df.columns and c not in LEAKAGE_COLUMNS]
    categorical = [c for c in CATEGORICAL_FEATURES if c in df.columns and c not in LEAKAGE_COLUMNS]
    return numeric, categorical


def temporal_split(df: pd.DataFrame, test_start_year: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = df[df["year"] < test_start_year].copy()
    test = df[df["year"] >= test_start_year].copy()
    if train.empty or test.empty:
        raise ValueError("Temporal split produced an empty train or test set.")
    return train, test


def aggregate_to_race(scored: pd.DataFrame, score_col: str = "runner_risk") -> pd.DataFrame:
    rows = []
    for race_key, group in scored.groupby("race_key"):
        scores = np.clip(group[score_col].to_numpy(dtype=float), 0, 0.999999)
        ordered = np.sort(scores)[::-1]
        rows.append(
            {
                "race_key": race_key,
                "year": int(group["year"].iloc[0]),
                "RaceCourseName": group["RaceCourseName"].iloc[0] if "RaceCourseName" in group else "",
                "RaceType": group["RaceType"].iloc[0] if "RaceType" in group else "",
                "n_runners": int(len(group)),
                "race_target_fall": int(group["target_fall"].max()),
                "race_fall_count": int(group["target_fall"].sum()),
                "risk_max": float(ordered[0]),
                "risk_top3_mean": float(np.mean(ordered[: min(3, len(ordered))])),
                "risk_mean": float(np.mean(ordered)),
                "risk_noisy_or": float(1 - np.prod(1 - scores)),
            }
        )
    return pd.DataFrame(rows)


def prepare_runner_data(path: str | Path, jump_only: bool = True) -> pd.DataFrame:
    df = read_runner_table(path)
    df = add_targets_and_keys(df)
    return select_jump_races(df) if jump_only else df
