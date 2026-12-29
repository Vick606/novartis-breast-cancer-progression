# Methodology

## Study design

The task uses information available through Day 99 to rank subsequent progression risk. `PROGRESS` indicates documented progression and `PROGRESSDAY` gives time to progression or censoring. Patients are observed beyond the landmark. Censored records remain in the survival analysis.

## Feature construction

Patient-level characteristics are joined to linked longitudinal and prior-treatment tables using patient IDs. Repeated measurements on the same day are summarized before calculating patient-level values. Missing measurements and absent records are handled separately where their meanings differ.

## Validation

Patient-level folds are stratified by event status. Encoding, imputation, scaling and constant-feature removal are fitted on training folds only. Comparisons use matched splits. Nested validation is used when selecting Cox penalties.

The competition averages Harrell's C-index across study types. Training contains only registry patients, so local validation cannot measure trial discrimination. Masking experiments assess sensitivity to unavailable predictors and cannot establish trial performance.

## Reproducibility

Record feature definitions, split seeds, penalties and aggregate scores for each experiment. Keep patient-level artifacts local. The Kaggle submission must run offline and generate the required CSV dynamically.
