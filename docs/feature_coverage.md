# Feature coverage

## Phase 3 audit

The core and extended feature tables preserved all 1,146 training patients and the six visible test placeholders. The reported tables contained 99 and 144 feature columns respectively. Alignment and landmark checks passed.

| Measurement | Training coverage |
|---|---|
| ECOG change | 917 patients, about 80% |
| Weight change | 954 patients, about 83% |
| Questionnaire changes | Missing for about 61–63% of patients |
| Prior medication progression fraction | Missing for about 77% of patients |
| ECG QTcF summaries | Missing for about 40% of patients |

## Interpretation

Change measures require two observed days. Their availability depends on assessment schedules as well as patient measurements. Keep levels and changes as separate candidates for comparison.

The prior medication fraction requires a recorded response. Its high missingness makes the later masking experiments important. ECG values also include extremes, so robust summaries and sensitivity checks are warranted.

Four extended features were constant in training. Constant-feature removal was fitted within each training fold. Coverage in the registry does not establish coverage or predictive value in the trial cohort.
