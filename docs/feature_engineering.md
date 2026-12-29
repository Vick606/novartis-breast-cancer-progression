# Feature engineering

## Landmark design

Features use information recorded through Day 99. Outcomes are separated before feature construction. Patient identifiers are retained for joins and alignment and excluded from model predictors.

## Feature blocks

| Block | Summary |
|---|---|
| Baseline | Age group, menopausal status, stage, metastatic involvement, receptor status and grade |
| Performance status | First and last ECOG grades and change across observed days |
| Vital signs | Patient-level summaries of weight, heart rate and blood pressure |
| Quality of life | Levels and changes in general and breast-cancer-specific questionnaire scores |
| Prior treatment | Counts of recorded medication, radiotherapy and surgery, with response summaries where available |
| Extended features | ECG, safety and medical-history summaries evaluated in ablations |

## Repeated measurements

Continuous measurements on the same day are summarized by their median. For conflicting same-day ECOG grades, the highest recorded grade is retained. Changes use the first and last observed days and require at least two observations on distinct days.

## Modeling choices

The Phase 9 candidate selected 31 predictors from the baseline, longitudinal and prior-treatment blocks. Categorical variables were encoded and numeric variables imputed and scaled within training folds. Constant encoded features were removed using the training fold.

## Limitations

Some longitudinal changes and prior-treatment responses are missing for many patients. Study-specific collection practices can affect these summaries. Their value in registry validation does not establish their value in the trial cohort.
