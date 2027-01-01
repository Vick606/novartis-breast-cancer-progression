# Novartis breast cancer progression prediction — findings summary

> **Update (1 January 2027):** This document retains the original Phases 1-9 findings below. The current project has 24 local phases and five reported Kaggle submissions. The user reports Submission 4 (the Phase 22 pair-logistic/interval-hazard blend) and Submission 5 (the fixed Phase 23 AFT/incumbent blend) each scored **0.68**; Submission 5 tied, not improved on, Submission 4. The attached Submission 5 output snapshot was empty, so both remain user-reported and not independently audited. Phases 23 (AFT) and 24 (clinical trends) completed with clean local runs, but neither cleared its frozen gate. The current public best remains 0.68. The user reports three submissions/day and best two selected for final scoring. Current records: `PROGRESS.md`, `docs/experiment_log.md`, `docs/findings.md`, `docs/community_evidence.md`, `docs/error_log.md` and `docs/trial_transfer_study.md`.

## Executive summary

The strongest simple candidate so far is a penalized Cox model using clinical, longitudinal and prior-treatment features with a fixed penalty of 1.0. It achieved a mean observational validation C-index of **0.6122** across two split seeds in Phase 9. The longitudinal-only fallback scored **0.6059**. The hidden clinical-trial cohort remains unvalidated.

The more recent P28D balanced pair-logistic anchor remains the best local registry model (mean C 0.6463 across its reported independent seed families). The Phase 23 AFT blend gained +0.00122 plain C, below its +0.002 gate. Phase 24's clinical-trend block gained +0.000605, below its +0.003 gate. Both were held locally. The user reports that an exploratory AFT blend submission tied the public best at 0.68; this single rounded aggregate score does not validate the missed local gate or establish trial performance.

## Data and competition

- Training contains 1,146 observational patients, 606 documented progression events and 540 censored observations.
- All patients belong to the Day-99 landmark risk set. The downloaded test file contains six synthetic placeholders. Kaggle replaces it with roughly 920 hidden patients, including about 346 clinical-trial patients.
- The metric is the mean of Harrell's C-index calculated separately for each study type. Higher submitted risk means earlier progression. Submission requires a Kaggle notebook producing `submission.csv` with `USUBJID` and `prediction`.
- Training has substantial structured missingness. Blank coded event breakdowns can represent no recorded events or pruned terms. Prior-treatment response and longitudinal changes are often missing.
- Preserve unknown codes, distinguish missing measurements from absent records, and use only information available by Day 99. Keep original CSVs unchanged.

## Feature engineering

- Patient-level features combine clinical baseline variables with ECOG, vital-sign and questionnaire summaries.
- Repeated continuous measurements on the same day use medians. Same-day ECOG uses the worst recorded grade. Changes require two observed days.
- Prior-treatment summaries provided the clearest additional observational signal. ECG and safety/history counts added little in the tested configurations.
- Polars and pandas produced matching raw values, IDs, nulls and features on the supplied data within 1e-9 tolerance. Use Polars for feature construction and pandas at the lifelines interface.

## Validation results

### Repeated fixed-penalty comparison (Phase 5)

| Configuration | Mean C-index |
|---|---:|
| Cox extended compact | 0.6084 |
| Cox longitudinal | 0.6031 |
| Cox baseline | 0.5989 |
| CatBoost extended compact | 0.5959 |
| CatBoost longitudinal | 0.5888 |
| CatBoost baseline | 0.5824 |

These are averages of five-fold means across three split seeds. They are observational estimates and reuse the same patients.

### Ablation and stress testing (Phase 7)

At the original penalty of 0.1, full Cox scored 0.6084. Removing prior-treatment features scored 0.6025; masking them only at validation scored 0.5984. Removing ECG or safety/history counts changed the score very little. The full Polars pipeline reproduced Phase 5 scores to floating-point precision.

### Penalty follow-up (Phase 9)

| Feature set | Fixed 1.0 | Nested tuned | Fixed 1.0, prior masked |
|---|---:|---:|---:|
| Longitudinal + prior | **0.6122** | 0.6087 | 0.6039 |
| Full compact | 0.6114 | 0.6098 | 0.6032 |
| Longitudinal only | 0.6059 | 0.6051 | 0.6059 |

Results average outer-fold means across two split seeds. The tuned model selected penalties from 0.3, 1, 3 and 10 using inner folds. Stronger penalties were sometimes selected, but the fixed 1.0 comparison performed better on these outer splits. Differences are small and the same patients recur across seeds.

## Phase 9 recommendation (historical)

1. Fit Cox with fixed penalty 1.0 using the longitudinal plus prior-treatment feature set defined in `src/tuning.py`.
2. Use the Polars feature builder and fold-safe preprocessing in `src/modeling.py`. For final fitting, learn preprocessing on all training patients and apply it to test patients.
3. Retain longitudinal-only Cox as a fallback. Define and validate any missing-prior fallback or blend before using it.
4. Generate finite risk scores for every test ID, preserving IDs as strings. Validate the exact two-column CSV and run offline within Kaggle's nine-hour limit.

## Limitations

- No labeled clinical-trial patients are available for validation. Masking experiments assess sensitivity to missing features and cannot establish trial performance.
- Feature choices were informed by earlier experiments on the same data. Nested penalty selection reduces tuning leakage, but the reported results remain exploratory.
- C-index measures ranking. Risk scores are not calibrated clinical probabilities, and the competition results do not establish clinical utility or readiness for patient care.
- Study-specific aliases and missingness need careful handling. Do not assume unverified equivalence across study settings.

## Artifacts and references

- Detailed history and decisions: `PROGRESS.md`
- Phase 7: `experiments/phase07_robustness/`
- Phase 8: `experiments/phase08_nested_cox/`
- Phase 9: `experiments/phase09_penalty_followup/`
- Methodology references: [TRIPOD+AI](https://www.bmj.com/content/385/bmj-2023-078378), [PROBAST+AI](https://www.bmj.com/content/388/bmj-2024-082505), [clinical prediction development](https://www.bmj.com/content/386/bmj-2023-078276)
