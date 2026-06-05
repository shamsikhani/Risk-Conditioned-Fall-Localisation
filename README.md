# Risk-Conditioned Fall Localisation

Public materials for the Phase 2 paper:

**Risk-Conditioned Fall Localisation in Broadcast Horse Racing via Historical Race Records**

This repository supports the MLSA 2026 submission on using historical pre-race records to prioritise broadcast horse-racing videos for fall review.

## What This Work Does

The study links two sources of information:

- historical race records from RaceDayData 2012-2025;
- a previously annotated set of 100 broadcast race videos from the Phase 1 computer-vision work.

The main question is:

> Can pre-race tabular information identify which race videos are most likely to contain a fall before a human or vision model reviews the video?

The model is intended as a triage and prioritisation tool. It is not designed to predict exactly which horse will fall, and it is not a standalone welfare decision system.

## Public Repository Contents

```text
code/
  Public Python implementation of the tabular risk model and aggregate analysis.

paper/mlsa_2026_phase2/
  Springer LNCS LaTeX source for the MLSA 2026 submission.

results/aggregate/
  Aggregate result tables used for reporting.

figures/
  Non-identifying figures generated from aggregate outputs.

schema/
  Notes describing the expected private input schema.
```

## Not Included

The following are not public and are not included in this repository:

- RaceDayData row-level runner tables;
- raw broadcast videos;
- protected video annotations;
- horse-level or rider-level score files;
- files containing horse names, rider names, race/video IDs, or timestamp queues;
- private proposal files from the Phase 1 video system.

The paper reports aggregate metrics and figures only. The repository is intended to make the modelling workflow, feature definitions, leakage exclusions, aggregate results, and LaTeX source auditable without redistributing protected data.

## Headline Results

The main population-risk validation used Hurdle and Chase races.

- Runner-level temporal holdout: AUROC 0.633, AUPRC 0.080 against a 4.6% base rate.
- Race-level temporal holdout using maximum runner risk: AUROC 0.633, AUPRC 0.499 against a 35.7% race-level base rate.
- Matched 100-video scoring: AUROC 0.624, AUPRC 0.677 for annotated fall-video ranking.
- Top 10 highest-risk matched videos contained 9 annotated fall videos.
- Strongest predictors by permutation importance included race type, rider career rides, track-obstacle runs, festival meeting, point-to-point runs, field size, course, and rider fall history.

## Method Summary

The tabular model is a histogram gradient-boosted classifier trained on pre-race race, horse, rider, previous-form, and market variables.

Fall-type outcomes are defined as:

```text
fell, unseated rider, brought down, slipped up
```

The following leakage-prone variables were excluded:

```text
RaceFalls, MeetFalls, RacePUs, MeetPUs, SameDayFalls, FollowingForm, Falls
```

The main validation split trained on 2012-2022 and tested on 2023-2025. Runner-level risk scores were aggregated to race level using maximum risk, top-three mean risk, mean risk, and noisy-or risk.

## Running the Public Code

Install dependencies:

```bash
python -m pip install -r code/requirements.txt
```

Run the analysis on a private runner-level table:

```bash
python code/run_phase2.py --runner-data data/private/runner_table.csv --out-dir outputs
```

The private input table is not provided. See `schema/README.md` and `code/README.md` for expected columns.

## Paper

The MLSA 2026 LaTeX source is in:

```text
paper/mlsa_2026_phase2/main.tex
```

The submission uses Springer LNCS format. The repository URL is included in the paper's Data Availability and Reproducibility section.

## Acknowledgements

We thank the Irish Horseracing Regulatory Board (IHRB) for providing access to the race video archive and grief event metadata.

## Funding

This publication has emanated from research conducted with the financial support of Science Foundation Ireland under Grant number [12/RC/2289_P2]. For the purpose of Open Access, the author has applied a CC BY public copyright licence to any Author Accepted Manuscript version arising from this submission.
