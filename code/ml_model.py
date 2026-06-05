from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder


@dataclass
class MetricSummary:
    unit: str
    n: int
    positives: int
    base_rate: float
    auroc: float
    auprc: float
    brier: float
    top10_rate: float
    top10_lift: float


def make_preprocessor(numeric: list[str], categorical: list[str]) -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), numeric),
            (
                "cat",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="constant", fill_value="MISSING")),
                        (
                            "encoder",
                            OrdinalEncoder(
                                handle_unknown="use_encoded_value",
                                unknown_value=-1,
                                encoded_missing_value=-1,
                            ),
                        ),
                    ]
                ),
                categorical,
            ),
        ],
        remainder="drop",
    )


def make_runner_model(numeric: list[str], categorical: list[str], random_state: int = 7) -> Pipeline:
    return Pipeline(
        steps=[
            ("preprocess", make_preprocessor(numeric, categorical)),
            (
                "model",
                HistGradientBoostingClassifier(
                    max_iter=160,
                    learning_rate=0.06,
                    max_leaf_nodes=31,
                    l2_regularization=0.1,
                    class_weight="balanced",
                    random_state=random_state,
                ),
            ),
        ]
    )


def fit_runner_model(
    train: pd.DataFrame,
    numeric: list[str],
    categorical: list[str],
    target_col: str = "target_fall",
    random_state: int = 7,
) -> Pipeline:
    model = make_runner_model(numeric, categorical, random_state=random_state)
    model.fit(train[numeric + categorical], train[target_col].astype(int))
    return model


def score_runner_model(model: Pipeline, df: pd.DataFrame, numeric: list[str], categorical: list[str]) -> np.ndarray:
    return model.predict_proba(df[numeric + categorical])[:, 1]


def _safe_metric(func, y_true: np.ndarray, y_score: np.ndarray) -> float:
    if len(np.unique(y_true)) < 2:
        return float("nan")
    return float(func(y_true, y_score))


def metric_summary(y_true: np.ndarray, y_score: np.ndarray, unit: str) -> MetricSummary:
    y_true = np.asarray(y_true).astype(int)
    y_score = np.asarray(y_score).astype(float)
    n_top = max(1, int(round(len(y_true) * 0.10)))
    order = np.argsort(y_score)[::-1][:n_top]
    base = float(np.mean(y_true)) if len(y_true) else float("nan")
    top_rate = float(np.mean(y_true[order])) if len(order) else float("nan")
    return MetricSummary(
        unit=unit,
        n=int(len(y_true)),
        positives=int(y_true.sum()),
        base_rate=base,
        auroc=_safe_metric(roc_auc_score, y_true, y_score),
        auprc=_safe_metric(average_precision_score, y_true, y_score),
        brier=float(brier_score_loss(y_true, y_score)) if len(np.unique(y_true)) > 1 else float("nan"),
        top10_rate=top_rate,
        top10_lift=top_rate / base if base else float("nan"),
    )


def permutation_table(
    model: Pipeline,
    test: pd.DataFrame,
    numeric: list[str],
    categorical: list[str],
    target_col: str = "target_fall",
    random_state: int = 7,
    repeats: int = 8,
) -> pd.DataFrame:
    features = numeric + categorical
    result = permutation_importance(
        model,
        test[features],
        test[target_col].astype(int),
        scoring="average_precision",
        n_repeats=repeats,
        random_state=random_state,
        n_jobs=-1,
    )
    rows = [
        {
            "feature": feature,
            "importance_mean_auprc_drop": float(mean),
            "importance_std": float(std),
        }
        for feature, mean, std in zip(features, result.importances_mean, result.importances_std)
    ]
    return pd.DataFrame(rows).sort_values("importance_mean_auprc_drop", ascending=False)
