# Code

This folder contains the public Phase 2 analysis code for the risk-conditioned fall-localisation study.

It does not include raw videos, RaceDayData, runner-level CSV files, proposal files, protected annotations, horse names, rider names, or row-level model scores.

## Files

- `config.py`: target definitions, feature lists, leakage exclusions, and default paths.
- `data_processing.py`: input loading, target creation, previous-form parsing, feature selection, temporal splitting, and race aggregation.
- `ml_model.py`: preprocessing, histogram gradient-boosting model, scoring, metrics, and permutation importance.
- `analysis.py`: race-level metric tables, review-yield summaries, calibration plots, importance plots, and summary writing.
- `run_phase2.py`: command-line entry point.
- `requirements.txt`: minimal Python dependencies.

## Expected Input

The code expects a private runner-level table with one row per runner start. The original study used RaceDayData 2012-2025 All Runners, but that dataset is not public.

At minimum, the table should contain:

- a date/year field, or an existing `year` column;
- race descriptors such as `RaceType`, `RaceCourseName`, `Going`, `RaceDistance`, `RaceRunners`, and `FenceCount`;
- horse/runner/rider history fields such as `HorseAge`, `TrackObstacleRuns`, `P2PRuns`, `CareerRides`, and `RiderFalls`, where available;
- `StartingPrice`, if using the market feature set;
- either a `target_fall` column, or an outcome column such as `Place\Grief` or `place_grief` from which the fall-type target can be derived.

The fall-type target is defined as:

```text
fell, unseated rider, brought down, slipped up
```

The following leakage-prone fields are excluded if present:

```text
RaceFalls, MeetFalls, RacePUs, MeetPUs, SameDayFalls, FollowingForm, Falls
```

## Run

From the repository root:

```bash
python -m pip install -r code/requirements.txt
python code/run_phase2.py --runner-data data/private/runner_table.csv --out-dir outputs
```

By default the script uses Hurdle and Chase races only. To include all race types:

```bash
python code/run_phase2.py --runner-data data/private/runner_table.csv --out-dir outputs --all-race-types
```

Outputs are written to the selected output directory:

- `results/runner_holdout_metrics.csv`
- `results/race_scores.csv`
- `results/race_metrics.csv`
- `results/review_yield.csv`
- `results/permutation_importance.csv`
- `results/calibration_deciles.csv`
- `figures/calibration_deciles.png`
- `figures/permutation_importance.png`
- `SUMMARY.md`

Do not commit private input data or generated row-level outputs.
