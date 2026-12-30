# Novartis breast cancer — improvement plan for 29 December 2026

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
