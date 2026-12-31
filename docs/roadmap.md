# Research roadmap

## Current position and next study

The best reported public score is **0.68** (Submission 4, user-reported); Submissions 1–3 reported 0.67. Submission 4's Phase 22 candidate did not pass its local robustness gate, and the trial half remains unmeasured. A single rounded public score is encouraging but not proof the model change caused a gain.

### Phase 23 — XGBoost AFT complementarity

Test the untried `survival:aft` objective against the current Phase 22 pair-logistic/interval-hazard blend on matched fresh registry folds. AFT is distinct from the already tested `survival:cox` and discrete-time hazard objectives, and natively represents right-censored times as lower/upper bounds. Candidate outputs are AFT alone and a frozen 50/50 within-fold rank blend with the incumbent. See `TOMORROW_PLAN.md` and `docs/experiment_log.md` for the prespecified settings, seeds and gate.

The reported allowance of three submissions per day and best-two final selection favors a small slate of genuinely distinct candidates, not an obligation to fill every slot or tune to the public board. Preserve the 0.68 entry and submit only after local output and Kaggle artifact validation.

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
