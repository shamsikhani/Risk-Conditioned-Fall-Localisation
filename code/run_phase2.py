from __future__ import annotations

import argparse
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from analysis import (
    calibration_deciles,
    ensure_output_dirs,
    plot_calibration,
    plot_importance,
    race_metric_table,
    review_yield_table,
    write_summary,
)
from config import Phase2Config
from data_processing import aggregate_to_race, available_features, prepare_runner_data, temporal_split
from ml_model import fit_runner_model, metric_summary, permutation_table, score_runner_model


def parse_args() -> argparse.Namespace:
    default = Phase2Config()
    parser = argparse.ArgumentParser(description="Run the Phase 2 risk-conditioned fall-localisation analysis.")
    parser.add_argument("--runner-data", type=Path, default=default.default_runner_data)
    parser.add_argument("--out-dir", type=Path, default=default.output_dir)
    parser.add_argument("--test-start-year", type=int, default=default.test_start_year)
    parser.add_argument("--all-race-types", action="store_true", help="Use all race types instead of Hurdle/Chase only.")
    parser.add_argument("--random-state", type=int, default=default.random_state)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dirs = ensure_output_dirs(args.out_dir)

    df = prepare_runner_data(args.runner_data, jump_only=not args.all_race_types)
    numeric, categorical = available_features(df)
    train, test = temporal_split(df, args.test_start_year)

    if not numeric and not categorical:
        raise RuntimeError("No usable features found in the runner table.")

    model = fit_runner_model(train, numeric, categorical, random_state=args.random_state)
    test_scores = score_runner_model(model, test, numeric, categorical)
    runner_summary = metric_summary(test["target_fall"].to_numpy(), test_scores, unit="runner")

    scored_test = test.copy()
    scored_test["runner_risk"] = test_scores
    race_scores = aggregate_to_race(scored_test, score_col="runner_risk")
    race_metrics = race_metric_table(race_scores)
    review_yield = review_yield_table(race_scores, score_col="risk_max")
    importance = permutation_table(model, test, numeric, categorical, random_state=args.random_state)

    deciles = calibration_deciles(test["target_fall"].to_numpy(), test_scores)

    pd.DataFrame([asdict(runner_summary)]).to_csv(dirs["results"] / "runner_holdout_metrics.csv", index=False)
    race_scores.to_csv(dirs["results"] / "race_scores.csv", index=False)
    race_metrics.to_csv(dirs["results"] / "race_metrics.csv", index=False)
    review_yield.to_csv(dirs["results"] / "review_yield.csv", index=False)
    importance.to_csv(dirs["results"] / "permutation_importance.csv", index=False)
    deciles.to_csv(dirs["results"] / "calibration_deciles.csv", index=False)

    plot_calibration(deciles, dirs["figures"] / "calibration_deciles.png")
    plot_importance(importance, dirs["figures"] / "permutation_importance.png")
    write_summary(runner_summary, race_metrics, review_yield, importance, dirs["root"] / "SUMMARY.md")

    print(f"Done. Outputs written to: {dirs['root']}")
    print(f"Runner AUROC={runner_summary.auroc:.3f}, AUPRC={runner_summary.auprc:.3f}")


if __name__ == "__main__":
    main()
