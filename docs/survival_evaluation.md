# Survival evaluation

## Concordance

Harrell's C-index measures how often a risk ranking agrees with observed event ordering among comparable pairs. A higher predicted risk should correspond to earlier progression. Equal risk scores contribute half credit for a comparable pair.

For example, if one observation has a documented event before another observation's follow-up ends, the pair can inform the ranking. If the earlier observation is censored, its event ordering is generally unknown. The implementation must also follow the competition's convention for tied times.

## Study weighting

The competition computes concordance within each study type and averages the two values equally. Cross-study pairs do not contribute. The available training labels cover the registry only.

## Validation protocol

- Split by patient and stratify folds by observed event status.
- Fit preprocessing on training folds and evaluate held-out patients.
- Check risk direction, tied predictions and equal study weighting with synthetic cases.
- Compare models on matched folds and report fold variability.
- Keep tuning inside inner folds when estimating performance after model selection.

## Interpretation

Concordance measures ranking and does not establish probability calibration or clinical usefulness. Censoring patterns can influence the estimate. Repeated folds reuse patients, and registry validation cannot establish trial performance.

See the [scikit-survival evaluation guide](https://scikit-survival.readthedocs.io/en/v0.27.0/user_guide/evaluating-survival-models.html) for a discussion of censoring and concordance.
