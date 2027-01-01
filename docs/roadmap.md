# Research roadmap

## Current position

The best reported public score is **0.68** (Submissions 4 and 5, user-reported); Submissions 1–3 reported 0.67. Submission 4 failed its local robustness gate, and the trial half remains unmeasured. Submission 5 used the Phase 23 AFT/incumbent blend as an explicit exploratory override; the user reports it tied at 0.68, not improved. Its attached output snapshot was empty, so the public score remains unaudited. Phases 23 and 24 both failed their frozen local plain-C thresholds.

### Phase 23 — XGBoost AFT complementarity (completed; hold)

The notebook completed without errors. AFT alone gained −0.003804 plain C versus the refit incumbent. The fixed 50/50 AFT/incumbent blend gained +0.001221, below its frozen +0.002 threshold. Both candidates were held; see `docs/experiment_log.md`.

### Phase 24 — within-landmark clinical trends (completed; hold)

The notebook completed without errors. Robust slopes from repeated ECOG/vital-sign observations gained +0.000605 mean plain C versus the refit P28D anchor, below the frozen +0.003 threshold. Masked, proxy, and positive-seed-count criteria passed; the candidate was held on the plain-C threshold. Details and the Section 5 dimension-error correction are in `docs/experiment_log.md` and `docs/error_log.md`.

No next candidate is preselected in this roadmap. Continue to preserve the user-reported 0.68 entry. The reported allowance of three submissions per day is capacity, not a mandate; do not tune to the public board.

## Historical research priorities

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

Record regressions as well as improvements. Public scores are rounded and can change with the evaluation sample. No local registry experiment can measure trial-stratum performance.
