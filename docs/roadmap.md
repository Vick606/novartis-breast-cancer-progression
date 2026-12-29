# Research roadmap

## Research priorities

The current baseline scored 0.67 publicly. Our local validation covers registry patients only. The trial stratum contributes half of the competition score, so improvements on registry folds may not carry over.

The [related competition research](research_review.md) motivates testing compact clinical features and survival boosting. Its reported gains are hypotheses for this project.

| Hypothesis | Comparison | Evidence to record |
|---|---|---|
| Compact clinical features transfer more reliably | Compare the current Cox features with a compact panel of stage, metastatic involvement, receptor status, grade, age and ECOG. Add prior treatment and questionnaire blocks separately. | Matched-fold C-index, feature coverage and results with selected blocks masked. |
| Shallow boosting captures useful interactions | Compare regularized XGBoost survival:cox with the fixed Cox baseline on the same feature panels. | Paired fold differences, convergence and runtime. |
| A blend improves ranking stability | Compare a small set of fixed rank blends against each component on held-out folds. | Paired gains and sensitivity to missing prior-treatment data. |

## 1. Clinical feature audit

Review feature definitions, study-specific availability and landmark timing. Check the meaning and sign of initial staging day before deriving time since staging. Avoid assigning anatomical names to masked sites without documentation.

## 2. Survival boosting

Compare a small set of regularized survival boosting configurations with the Cox baseline on matched patient folds. Preserve censoring in the training objective. Fit preprocessing within each training fold and keep model selection separate from final evaluation.

## 3. Ensemble evaluation

Evaluate a small set of fixed rank blends on held-out folds. Retain the baseline when gains are inconsistent. A trial-like registry subset or masking experiment can test sensitivity, but cannot establish trial performance.

## 4. Kaggle runs

Prepare offline notebooks, verify clean saved runs and validate submission files. Record scores and limitations after each submission. Review the current competition sharing terms before publishing solution code.

Use a submission slot only when the candidate has a clear research rationale and acceptable validation results. Record regressions as well as improvements. Public scores are rounded and can change with the evaluation sample.
