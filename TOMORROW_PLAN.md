# Novartis breast cancer — research status after Phase 24

## Current evidence and decision

- The user reports Submissions 4 and 5 each scored **0.68**; Submission 5 tied rather than improved on the prior best. Its attached output snapshot was empty, so record the score as user-reported and unaudited.
- Phase 22's frozen gate failed: mean paired plain gain +0.001052 (2/3 positive seed families), prior-masked gain −0.008250, and trial-like registry-proxy gain −0.002708. The saved decision remains `hold_no_candidate_passed`.
- Phase 23 completed: the AFT/incumbent blend gained +0.001221 plain C, below the frozen +0.002 threshold; AFT alone lost −0.003804. Both candidates were held.
- Phase 24 completed: the clinical-trend block gained +0.000605 plain C, below the frozen +0.003 threshold. Other frozen criteria passed, but the candidate was held.
- At the user's explicit direction, `kaggle/23_submission_05_aft_blend.ipynb` was prepared using the fixed Phase 23 AFT/incumbent blend as an exploratory override. The user reports that it scored 0.68 publicly; the frozen local hold remains unchanged.
- The user reports an allowance of three submissions daily, with the best two used for the final. This supersedes the earlier lifetime cap; it is capacity, not a requirement to fill all three slots.
- There are no trial labels in local training data. The 0.68 is a useful public observation but does not establish a reproducible improvement or guarantee the private score.

## Phase 23 — censored-time AFT complementarity (completed)

- **Why this next:** XGBoost `survival:cox` was tested, but the distinct `survival:aft` objective has not been evaluated locally. AFT models censored event times as intervals, potentially adding a different ordering signal to the best-performing public candidate. Its censored-label API and risk interpretation are documented in the [official XGBoost AFT guide](https://xgboost.readthedocs.io/en/stable/tutorials/aft_survival_analysis.html).
- **Frozen candidates:** AFT alone; and an equal 50/50 within-fold percentile-rank blend of AFT with the re-estimated Phase 22 Submission 4 pair-logistic/interval-hazard recipe. The incumbent was refit on the same folds.
- **Inputs/labels:** P28D's 116-predictor panel. Convert follow-up to days after the Day-99 landmark; event labels are `[duration, duration]`, right-censored labels `[duration, +inf)`. AFT risk is negative predicted survival time. Keep all preprocessing fold-safe.
- **Model protocol:** XGBoost hist CPU; `survival:aft`, normal loss, scale 1.2; reuse Phase 14 shallow-tree settings (`max_depth=2`, `eta=0.03`, `min_child_weight=10`, `lambda=5`, `max_bin=64`, `nthread=4`) and 250 rounds. No parameter search.
- **Validation:** matched five-fold event-by-follow-up-quartile splits, fresh seeds 7301/7302/7303, plain C, prior-masked sensitivity and the fixed trial-like registry proxy. Frozen gate for either candidate: mean paired plain-C gain >= +0.002 vs incumbent, positive gain in >=2/3 seed families, mean masked and proxy deltas each >= -0.002; any undefined required score means hold. Report OOF rank correlation as a complementarity diagnostic, not a tuning target.
- **Submission slate:** if supported, prepare AFT alone and AFT+incumbent as two genuinely distinct predictions. The third daily slot is available for a separately validated trend-feature candidate, not a post-hoc weight tweak; leave it unused if unsupported. The best-two rule limits the downside of a lower public entry, but it does not make board tuning valid.
- **Result:** AFT alone mean paired plain gain −0.003804; blend gain +0.001221 (3/3 positive seed families), masked gain −0.001076, proxy gain +0.003037. The blend missed the frozen +0.002 plain threshold. Both candidates are `hold_no_candidate_passed`; no Kaggle candidate was prepared.
- **Notebook/artifacts:** `notebooks/23_aft_complementarity.ipynb`; audited outputs are recorded in `experiments/phase23_aft_complementarity/` (local/ignored).

## Phase 24 — within-landmark clinical trends (completed)

Tested robust Theil-Sen slopes for ECOG and vital signs, requiring at least three distinct days; same-day ECOG readings were collapsed to the worst grade and vital signs to the median. Visit counts, schedules and questionnaires were excluded. On fresh seeds 7401/7402/7403, mean plain gain was +0.000605 (positive in 2/3 seed families), masked gain +0.000442, and trial-like registry-proxy gain +0.000556. The frozen plain-gain threshold was +0.003, so the saved decision is `hold_no_candidate_passed`.

The Section 5 dimension mismatch between raw and one-hot-expanded panels was fixed by fitting separate fold-safe preprocessing transforms and models for the anchor and trend panels; see E10 in `docs/error_log.md`. No Kaggle submission candidate has been prepared from Phase 24.

## Submission 4 — completed, exploratory interval-hazard rank blend

- Candidate was a 50/50 within-`STUDYTYPE` rank blend of P28D balanced pair logistic and pooled interval hazard.
- Local gate failed; the user reports public 0.68. Submission 5 is reported to tie this score; do not rewrite either local gate outcome.
- Full local results and the public-score caveat are recorded in `PROGRESS.md`, `docs/experiment_log.md`, and `docs/findings.md`.

## Submission 5 — completed, exploratory AFT blend

- Fixed within-`STUDYTYPE` rank weights: 0.50 AFT, 0.25 pair logistic, 0.25 interval hazard; this exactly follows the evaluated Phase 23 blend.
- Phase 23's local gate missed the +0.002 plain-C threshold. At the user's explicit direction, the candidate was submitted as an exploratory override.
- The user reports a public score of 0.68, tying Submission 4. The attached output snapshot was empty, so the score remains unaudited; no trial-performance inference follows.

## Phase 22 — interval-hazard rank blend (completed)

- The local experiment's prespecified gate remains unchanged: mean paired plain gain >= +0.003; positive plain gain in at least 2/3 seed families; mean prior-masked and proxy gains each >= -0.002; any undefined required score means hold.
- The user-run local notebook and artifacts were audited; see `PROGRESS.md` and `docs/experiment_log.md` for full counts and results. The local run was validation only and does not establish trial performance or predict the public score.

## Historical plan

The following sections preserve the original pre-Phase-20 plan for context. Their dated submission-slot schedule and execution order have been superseded by the current Phase 23 plan and Submission 4 result above.

## Status after Phase 18 (30 December 2026)

- The trial-transfer candidates (schedule-invariant panel, SurvivalPFN membership, and their blends) all failed the prespecified Phase 18 gates on fresh seeds 11/211/311. **The slot is held.**
- The locally testable trial-transfer hypothesis space is exhausted; the domain-feature extension in the anchor remains the only confirmed lever (+0.0133, Phase 16).
- Recommendation: complete the portfolio; no further submission without evidence that clears a gate.

## Probe result — score decomposition (30 December 2026)

- The registry-reversed probe of Submission 3 printed **0.53** → **registry C 0.64, trial C 0.70** (±0.01 on the two-decimal board).
- The trial stratum carries the larger gap to the published 0.71-0.73 cluster; the local registry harness matched the hidden registry half within 0.01 (0.6428 vs 0.64).
- Indicated next arm: trial-transfer study of the Apache-2.0 0.71-0.73 recipes, plus optionally the locally measurable registry-side trajectory features. Trial performance cannot be validated locally.

## Status after Submission 3 (30 December 2026)

- Submission 3 (balanced pair logistic, selected by the prespecified Phase 17 rule) ran cleanly offline and scored **0.67** — the third consecutive identical public score.
- Local registry validation improved from 0.6122 (Submission 1 family) to 0.6428 across three model families; the stratified public board did not move.
- The self-imposed three-slot discipline is exhausted. Next direction — a reversed-order probe to decompose our own score, a trial-transfer study of the 0.71-0.73 public recipes, or portfolio completion — awaits the user's decision.

## Status after Submission 2 (29 December 2026)

- Submission 2 (XGBoost-250, compact panel without questionnaires) ran cleanly offline and scored **0.67**, no improvement over Submission 1. Slot 2 is consumed.
- The planned local registry gains (+0.015 C-index) did not move the stratified public leaderboard.
- Slot 3 (frozen rank blend) is held. A research phase precedes any further submission.

## Starting point

- Submission 01 scored **0.67** on the public leaderboard, as reported by the user. The user reported a leader at **0.84**. The leaderboard values were not independently verified in this review.
- The offline SciPy Cox notebook completed on Kaggle. It used 31 selected predictors, 84 encoded features and an L2 penalty of 1.0. Its six placeholder predictions closely matched the earlier lifelines implementation.
- The local Phase 9 fixed longitudinal-plus-prior Cox averaged **0.6122** across two repeated five-fold splits. These are reused registry patients and exploratory feature choices.
- Local `train.csv` contains 1,146 registry patients (`STUDYTYPE=2`) and zero trial patients (`STUDYTYPE=1`). The six supplied test rows are placeholders.

## Scoring and the main uncertainty

The competition description specifies the mean of Harrell C within each study type, with equal weight for trial and registry. Higher prediction means earlier progression. The public leaderboard uses a stratified 35% of test subjects and the private leaderboard uses the remaining 65%. See [competition evaluation](https://www.kaggle.com/competitions/novartis-breastcancer/overview/evaluation) and the supplied `1-overview.txt` and `2-Dataset-Description.txt`.

Our local scores estimate registry discrimination only. Trial performance is unknown. The 0.17 public gap cannot be attributed to either stratum from the aggregate score. More compute cannot supply missing trial labels. Do not infer hidden cohort outcomes from the six placeholder rows.

## Research and proposed experiments

1. **Audit transfer and semantics first.** Review `STUDYTYPE`, train-constant columns, missingness and documented study-specific fields. Flag features unavailable in registry training and exclude them from learned predictors. Check prior response and assessment timing against the Day-99 cutoff. Run registry validation with prespecified masking of potentially unavailable features. Masking is a sensitivity test and cannot estimate trial C.
2. **Build a compact clinical feature set.** Test baseline metastatic sites, stage, grade, receptor status, age, menopausal status, ECOG and questionnaire level/change, plus prior therapy. Test days since initial staging using `STAGEINITDAY` only after checking its meaning, sign and missingness. Do not assign anatomical names to masked `METALOC` codes without documentation. Compare a baseline-only model and add feature blocks one at a time.
3. **Compare survival objectives.** Keep Cox as the anchor. Try shallow regularized XGBoost `survival:cox` and optionally `survival:aft` if the installed offline environment supports them. Encode censoring correctly and reverse AFT predicted time to a risk ordering. Compare with the previously tested CatBoost Cox rather than assuming a tree model wins.
4. **Validate on identical splits.** Use the same event-stratified five-fold splits for all models, starting with seeds 42, 123 and 2026. Fit imputers, encoders, scaling and feature selection inside training folds. Report fold-level C, paired differences, masking results and event counts. Use nested validation for choices made by tuning. Repeated folds reuse patients and are not independent confidence intervals. Keep a fresh split seed for a final sensitivity check.
5. **Evaluate a simple blend.** Combine out-of-fold risk ranks with prespecified weights and evaluate on held-out folds. Freeze weights before Kaggle use. A rank blend can help if models make different errors, but is unproven. Keep the current baseline as a fallback.

## Three submission slots

| Slot | Candidate | Gate before submitting |
|---|---|---|
| 1 | Compact clinical Cox with audited transferable features | Beats or matches baseline on repeated registry CV and is less sensitive to masking, or has a clear prespecified transfer rationale. |
| 2 | Shallow survival boosting on the best audited feature set | Stable paired results and an offline Kaggle run; submit only if it offers a credible improvement or distinct complementary ranking. |
| 3 | Frozen Cox/boosting rank blend | Held-out blend evaluation supports it. Otherwise hold the slot for a stronger candidate. |

These are candidate experiments, not guaranteed improvements. The user previously requested each submission improve on the last. Public scores are noisy, so use a new slot only when evidence supports the candidate and record any regression honestly. If no candidate qualifies, leave slots unused. Avoid repeatedly optimizing to the public leaderboard.

## Execution order

- Morning — audit feature semantics, create a new local notebook with Markdown before every code cell, and establish paired validation against Submission 01.
- Midday — run compact-feature ablations and the first survival boosting comparison. Save per-fold scores and out-of-fold predictions under a new experiment directory.
- Afternoon — review masking and held-out results, evaluate a small fixed blend, then prepare only qualified Kaggle candidates. User runs notebooks and shares outputs for review.
- Before each submission — use a clean Kaggle **Save & Run All**, Internet off, accelerator none for CPU candidates, no external installation dependencies unless verified offline. Confirm successful version, `submission.csv`, IDs, finite predictions and runtime within nine hours. Hidden test size must be dynamic.
- After each submission — record version, features, validation results, public score and any failures in `PROGRESS.md`. Preserve the 0.67 submission as the current known best until a better one is observed.

## Sources

- [Novartis-funded study of RIBECCA and RIBANNA survival prediction](https://www.novartis.com/sites/novartis_de/files/Merzhevich-ML-Prediction-of-OS-PFS-in-aBC-2025.pdf) identifies prior treatment, metastasis, time from diagnosis, quality of life and ECOG as informative in its pooled analysis. Its time-specific IPCW evaluation differs from the competition metric and it lacks external validation.
- [BMJ clinical prediction development guide](https://www.bmj.com/content/386/bmj-2023-078276.full-text.print) and [external validation guide](https://www.bmj.com/content/384/bmj-2023-074820.long) explain population and measurement differences and the need for external validation.
- [Scikit-survival evaluation guide](https://scikit-survival.readthedocs.io/en/v0.27.0/user_guide/evaluating-survival-models.html) discusses concordance and censoring.
- [XGBoost AFT guide](https://xgboost.readthedocs.io/en/latest/tutorials/aft_survival_analysis.html) documents censored interval labels.
- [Nested cross-validation guidance](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) explains selection bias.
- [Public competitor write-up](https://www.ajuarez93.com/competitions/novartis-breast-cancer) reports a different compact feature set and public scores around 0.70. This is self-reported and cannot establish what the leader uses.
