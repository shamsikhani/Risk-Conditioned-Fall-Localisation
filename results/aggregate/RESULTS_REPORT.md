# Risk-Conditioned Fall Localisation: Experiment Results

## What Was Run

- Built a clean all-race-type runner dataset from RaceDayData.
- Used Hurdle/Chase as the primary population-risk analysis, then used an all-race-type pre-2024 model to score the matched phase-1 video races.
- Defined current fall outcomes from `Place\Grief` in {fell, unseated rider, brought down, slipped up}.
- Excluded leakage-prone or ambiguous columns: `RaceFalls`, `MeetFalls`, `RacePUs`, `MeetPUs`, `SameDayFalls`, `FollowingForm`, and `Falls`.
- Trained historical risk models and scored the 100 phase-1 videos with a pre-2024 model.
- Combined race risk with the existing video proposal outputs for triage and global candidate review.

## Headline Results

- Runner-level temporal holdout, history+market model: AUROC 0.633, AUPRC 0.080 against a base rate of 0.046.
- Race-level temporal holdout using max runner risk: AUROC 0.633, AUPRC 0.499 against a base rate of 0.357.
- Matched 100-video pre-2024 scoring vs annotated fall videos: AUROC 0.624, AUPRC 0.677.
- Actual faller pre-race rank in matched RaceDay fall races: top-1 0.203, top-3 0.322, top-5 0.610; random top-3 expectation 0.307.
- Existing video proposals: Recall@10 within 30s = 1.000 over 51.000 annotated fall videos.
- Reviewing 20 videos and 10 candidates/video: video-only recall 0.373, risk-only recall 0.275, risk x video recall 0.353.
- Global candidate queue, top 100 candidate windows at 30s: video-only recall 0.961, risk-max x clip recall 0.882.

## Interpretation

- The historical table provides a real pre-race prior: the top 10% of runner starts in the temporal holdout have about 2.2x the base fall rate, and the top 10% of matched video races by max risk contain 90% annotated fall videos versus a 51% base rate.
- The risk prior should be framed as triage, calibration, and explanation. It does not replace visual evidence for timestamp ranking; on the final proposal files, video-only global candidate ranking remains strongest.
- The existing proposal metrics are final operational proposal outputs, not a new leakage-free LOGO video evaluation. Use the phase-1 LOGO/held-out numbers for unbiased video-localisation claims, and use these outputs for the risk-conditioned systems analysis.

## Strongest Permutation Features

- RaceType: AUPRC drop 0.0315
- CareerRides: AUPRC drop 0.0023
- TrackObstacleRuns: AUPRC drop 0.0023
- IsFestivalMeeting: AUPRC drop 0.0016
- P2PRuns: AUPRC drop 0.0013
- RaceRunners: AUPRC drop 0.0007
- RaceCourseName: AUPRC drop 0.0007
- MaximumRunners: AUPRC drop 0.0007
- DayRides: AUPRC drop 0.0005
- RiderFalls: AUPRC drop 0.0005
- StartingPrice: AUPRC drop 0.0005
- MeetRunners: AUPRC drop 0.0004

## Files

- `results/population_runner_metrics.csv`
- `results/population_race_metrics.csv`
- `results/faller_within_race_rank_summary.csv`
- `results/video_localisation_metrics_existing_proposals.csv`
- `results/video_triage_metrics.csv`
- `results/global_candidate_review_metrics.csv`
- `figures/*.png`
- `results/calibration_deciles_history_market_temporal_holdout.csv`
- `results/permutation_importance_history_market.csv`

Detailed row-level outputs such as matched runner risk scores, matched video identifiers, candidate timestamp queues, and faller examples are not included in the public repository because they may contain protected race/video identifiers, horse names, rider names, or row-level records.
