from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ml_model import MetricSummary, metric_summary


def ensure_output_dirs(out_dir: Path) -> dict[str, Path]:
    dirs = {
        "root": out_dir,
        "results": out_dir / "results",
        "figures": out_dir / "figures",
    }
    for path in dirs.values():
        path.mkdir(parents=True, exist_ok=True)
    return dirs


def race_metric_table(race_scores: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for score_col in ["risk_max", "risk_top3_mean", "risk_mean", "risk_noisy_or"]:
        if score_col not in race_scores.columns:
            continue
        summary = metric_summary(
            race_scores["race_target_fall"].to_numpy(),
            race_scores[score_col].to_numpy(),
            unit=f"race:{score_col}",
        )
        rows.append(asdict(summary))
    return pd.DataFrame(rows)


def review_yield_table(race_scores: pd.DataFrame, score_col: str = "risk_max") -> pd.DataFrame:
    rows = []
    y = race_scores["race_target_fall"].astype(int).to_numpy()
    scores = race_scores[score_col].astype(float).to_numpy()
    order = np.argsort(scores)[::-1]
    positives = int(y.sum())
    for fraction in [0.05, 0.10, 0.20, 0.30]:
        n_review = max(1, int(round(len(y) * fraction)))
        selected = order[:n_review]
        hits = int(y[selected].sum())
        rows.append(
            {
                "score": score_col,
                "review_fraction": fraction,
                "races_reviewed": n_review,
                "hit_races": hits,
                "event_rate": hits / n_review if n_review else np.nan,
                "capture_rate": hits / positives if positives else np.nan,
            }
        )
    return pd.DataFrame(rows)


def calibration_deciles(y_true: np.ndarray, y_score: np.ndarray) -> pd.DataFrame:
    df = pd.DataFrame({"y": y_true, "score": y_score})
    df["decile"] = pd.qcut(df["score"].rank(method="first"), 10, labels=False) + 1
    return (
        df.groupby("decile", as_index=False)
        .agg(n=("y", "size"), observed_rate=("y", "mean"), mean_score=("score", "mean"))
        .sort_values("decile")
    )


def plot_calibration(deciles: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.bar(deciles["decile"], deciles["observed_rate"], color="#2f6f73", alpha=0.8, label="Observed")
    ax.plot(deciles["decile"], deciles["mean_score"], color="#9b2f5d", marker="o", label="Mean score")
    ax.set_xlabel("Predicted-risk decile")
    ax.set_ylabel("Fall rate / mean score")
    ax.set_title("Risk Deciles on the Holdout Set")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def plot_importance(importance: pd.DataFrame, path: Path, top_n: int = 15) -> None:
    top = importance.head(top_n).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.barh(top["feature"], top["importance_mean_auprc_drop"], color="#4e79a7")
    ax.set_xlabel("AUPRC drop after permutation")
    ax.set_title("Most Influential Predictors")
    fig.tight_layout()
    fig.savefig(path, dpi=220)
    plt.close(fig)


def write_summary(
    runner_summary: MetricSummary,
    race_metrics: pd.DataFrame,
    review_yield: pd.DataFrame,
    importance: pd.DataFrame,
    out_path: Path,
) -> None:
    lines = [
        "# Phase 2 Risk-Conditioned Localisation Summary",
        "",
        "## Runner-Level Holdout",
        "",
        f"- N: {runner_summary.n}",
        f"- Positives: {runner_summary.positives}",
        f"- Base rate: {runner_summary.base_rate:.4f}",
        f"- AUROC: {runner_summary.auroc:.3f}",
        f"- AUPRC: {runner_summary.auprc:.3f}",
        f"- Top 10% rate: {runner_summary.top10_rate:.3f}",
        "",
        "## Race-Level Scores",
        "",
        "```",
        race_metrics.to_string(index=False),
        "```",
        "",
        "## Review Yield",
        "",
        "```",
        review_yield.to_string(index=False),
        "```",
        "",
        "## Top Predictors",
        "",
    ]
    for row in importance.head(12).itertuples():
        lines.append(f"- {row.feature}: {row.importance_mean_auprc_drop:.4f}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
