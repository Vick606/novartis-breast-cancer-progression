# Novartis competition progress

Last updated 2026-12-31

## Working conventions

- Activate `.venv\Scripts\Activate.ps1` before interactive Python work.
- Each notebook code cell must have a preceding Markdown cell with a brief explanation.
- Keep raw CSVs unchanged. Read patient identifiers as strings.
- Put reusable logic in `src/` as it stabilizes. Fit learned preprocessing within training folds.
- Update this log after each phase with findings, decisions, blockers and next steps.
- The assistant writes notebooks. The user runs and saves them. Review saved outputs before advancing.

## Phase status

| Phase | Notebook | Status |
|---|---|---|
| 1. Data audit | `notebooks/01_data_audit.ipynb` | Initial audit executed |
| 2. Preprocessing | `notebooks/02_data_preprocessing.ipynb` | Executed and reviewed |
| 3. Feature engineering | `notebooks/03_feature_engineering.ipynb` | Executed and reviewed |
| 4. Survival baselines | `notebooks/04_survival_baselines.ipynb` | Executed and reviewed, refinement pending |
| 5. Optimization and validation | `notebooks/05_model_optimization.ipynb` | Repeated validation executed and reviewed |
| 6. Polars feature parity | `notebooks/06_polars_feature_parity.ipynb` | Executed and reviewed, parity passed |
| 7. Robustness and ablation | `notebooks/07_robustness_ablation.ipynb` | Executed and reviewed |
| 8. Controlled Cox tuning | `notebooks/08_nested_cox_tuning.ipynb` | Executed and reviewed, penalty boundary follow-up recommended |
| 9. Stronger penalty follow-up | `notebooks/09_penalty_followup.ipynb` | Executed and reviewed |
| 10. Kaggle submission | `kaggle/10_submission_01_cox.ipynb` | Kaggle committed run failed on missing dependency |

## Phase 1 findings

- Verified project interpreter is Python 3.14.7 in the project .venv.
- Executed all seven audit code cells successfully with no notebook errors.
- Train has 1,146 patients and 295 columns including targets. Test contains six synthetic placeholders.
- Training contains 606 progression events and 540 censored patients, all in study type 2.
- Mean training cell missingness is 32.81%. There are 58 constant columns.
- No train/test ID overlap, orphan table rows, missing table IDs or exact duplicate table rows were found.
- Baseline feature names and longitudinal table schemas match the provided placeholders.
- No longitudinal or prior-treatment day values above 99 were found in the checked tables.

## Decisions and limitations

- Keep original CSVs unchanged. Treat missingness according to the data dictionary.
- Exclude targets and identifiers from predictors. Preserve study-specific columns for review before deciding how to harmonize them.
- The placeholder test data cannot establish clinical-trial performance. Training labels cover observational patients only.
- Use lifelines and boosted survival models initially. The scikit-survival installation failed because ECOS required a Windows source build.

## Next work

1. Use longitudinal plus prior-treatment Cox with fixed penalty 1.0 as the leading observational candidate.
2. Retain longitudinal-only Cox as a missing-prior fallback. Consider the full fixed-penalty model as a comparison.
3. Prepare the offline Kaggle notebook and validate the submission format and hidden-test-safe processing.

## Blockers

No blocker for the initial audit. Scikit-survival remains unavailable in the current Windows environment.

## Phase 2 preparation

- Reviewed the saved Phase 1 notebook. All seven code cells have execution counts and no error outputs.
- Added `src/data.py` for deterministic numeric loading, patient ID checks, linked-table integrity and target separation.
- Wrote `notebooks/02_data_preprocessing.ipynb` with Markdown before each code cell.
- User ran Phase 2. All eight code cells completed without errors in the project .venv.
- Phase 2 preserves missing values and coded values for review and does not fit imputers.

## Phase 2 review and decisions

- 974 patients have zero SAE totals and blank SOC breakdowns. Another 15 have positive SAE totals with blank SOC breakdowns. Preserve the distinction. The data dictionary notes rare terms can be pruned.
- CTCAE and medical history have 775 and 228 zero-total blank SOC breakdowns respectively. Neither has positive-total all-blank SOC rows. Medication ATC has no all-blank rows.
- Coded SOC/ATC sums can be below totals. Retain the supplied totals independently. Do not reconstruct pruned terms.
- Preserve unknown/not-applicable codes such as ETHNIC 97/98 and HISTGRAD 99. Distinguish them from missing values when encoding.
- ECG has 13 repeated patient/day groups with conflicting measurements. Use a documented within-day numeric summary before calculating trends, and retain a duplicate-day indicator if useful. ECG QTcF reaches 952.9 ms, so use robust summaries and examine sensitivity to extremes.
- ECOG has one repeated patient/day group with conflicting grades. Choose and document a deterministic within-day rule before deriving change.
- PriorMED has 747 missing response values. Check the masking rules and retain missing responses. Do not interpret blanks as stable disease or no progression.
- Linked tables have no observed day values above 99. No imputation or alias mapping has been learned.
- Phase 3 can proceed with these rules documented. Fit any learned imputation and encoding within validation folds.

## Phase 3 preparation

- Added `src/features.py` and `notebooks/03_feature_engineering.ipynb`. The user will execute the notebook.
- Candidate core features include baseline clinical variables and ECOG, vital sign and questionnaire summaries.
- Extended features add ECG, prior-treatment summaries and selected observational baseline fields. Transferability remains unverified.
- Continuous repeated-day values use medians. Same-day ECOG uses the worst recorded grade. Change requires at least two observed days.
- No outcome-based feature selection, imputation or alias mapping is performed.

## Phase 3 review

- All seven saved code cells completed without errors using the project .venv.
- Core has 99 features and extended has 144, each with 1,146 training rows and six placeholder test rows. Alignment, schema and leakage-boundary checks passed.
- ECOG change is available for 917 patients and weight change for 954. QS changes are missing for about 61–63% of patients, largely because two observed days are required. Keep levels and changes as separate candidates.
- PriorMED progression fraction is missing for about 77% of patients. ECG QTcF summaries are missing for about 40%; the maximum remains 952.9 ms. Evaluate these features through ablation and sensitivity checks.
- Four extended features are constant in training. Handle constant removal within each training fold.
- Before modeling, encode nominal category and special unknown codes appropriately, fit imputation and scaling inside folds, and retain ID only for alignment.
- Core is a candidate feature set. Trial availability and alias equivalence remain unverified. The synthetic test data cannot measure trial performance.

## Methodology review before Phase 4

- Reviewed TRIPOD+AI (2024), PROBAST+AI (2025), BMJ clinical prediction guidance and survival-model guidance. These support transparent reporting, careful missing-data handling, overfitting control and appropriate validation.
- Our landmark, censoring-aware and fold-safe plan aligns in principle. Clinical validity has not been established.
- Phase 4 should test the exact competition C-index, encode categorical and unknown codes deliberately, fit preprocessing on training folds, compare simple penalized baselines and report validation variability.
- Assess core versus extended features and missingness sensitivity. Trial performance cannot be measured from observational labels or synthetic placeholders.
- Clinical deployment would additionally require independent validation, calibration at clinically relevant horizons, assessment of clinical utility and subgroup performance. The competition scores risk ranking only.
- References
  - TRIPOD+AI https://www.bmj.com/content/385/bmj-2023-078378
  - PROBAST+AI https://www.bmj.com/content/388/bmj-2024-082505
  - Clinical model development https://www.bmj.com/content/386/bmj-2023-078276
  - Survival evaluation https://www.stratos-initiative.org/wp-content/uploads/2023/07/McLernonetal-2023.pdf
  - FDA oncology endpoints https://www.fda.gov/media/71195/download

## Phase 4 preparation

- Added `src/modeling.py` and `notebooks/04_survival_baselines.ipynb`. The user will execute the notebook.
- The notebook checks C-index direction, ties and equal stratum weighting using synthetic examples.
- Compare penalized Cox and CatBoost Cox using the same five event-stratified patient folds and two compact feature sets.
- Fit encoding, numeric imputation, scaling and constant removal within each training fold.
- The initial comparison uses seed 42 and fixed model settings. It is exploratory and requires repeated validation.
- Notebook execution saves fold scores and out-of-fold risks under `experiments/phase04_seed42/` for later review.

## Phase 4 review

- All eight code cells ran without errors. Metric checks passed and no Cox convergence warnings appeared in the saved outputs.
- Seed 42 mean C-index and fold SD respectively were 0.5972 / 0.0267 for Cox baseline, 0.5947 / 0.0305 for Cox longitudinal, 0.5912 / 0.0348 for CatBoost longitudinal and 0.5844 / 0.0221 for CatBoost baseline.
- All 1,146 out-of-fold IDs are unique and match training IDs. All saved predictions are finite.
- One-hot encoding warned about unseen validation categories. Column 3 is STAGEBSL. Fold 1 had one unseen code 1 and fold 5 had two unseen code 3 values. They were encoded as all zeros, like the dropped reference category.
- Refine unknown-category handling before repeated validation. Keep the original results as a reference. The small differences between configurations do not establish a winner.
- Polars is preferred for new data loading and aggregation where helpful. Preserve pandas at lifelines and other pandas-dependent interfaces. Any migration must preserve patient alignment, null semantics and feature values.

## Phase 5 preparation

- Added a full one-hot policy for Phase 5. Unseen categories map to all zeros, distinct from known categories when multiple levels survive training-fold constant removal. Phase 4 retains the legacy policy.
- Created `notebooks/05_model_optimization.ipynb` for three split seeds, five folds, two models and three feature sets. This is 90 fits with fixed model settings.
- The notebook saves per-seed scores and out-of-fold predictions under `experiments/phase05_repeated/`.
- No hyperparameter search or Polars migration has been performed. Review repeated results first.

## Phase 5 review

- All seven code cells completed without errors. The category checks passed.
- All 90 fits completed. Each seed has 30 fold/configuration results. Each out-of-fold file has 1,146 unique IDs matching training, with no nonfinite predictions.
- Mean C-index across seed means was 0.6084 for extended compact Cox, 0.6031 for longitudinal Cox, 0.5989 for baseline Cox, 0.5959 for extended compact CatBoost, 0.5888 for longitudinal CatBoost and 0.5824 for baseline CatBoost.
- Extended compact Cox led on all three split seeds. Its seed means ranged from 0.6051 to 0.6116. The seeds reuse patients, so the reported spread is descriptive and is not an independent confidence interval.
- Prioritize extended compact Cox for ablation and robustness checks. The extended features include study-sensitive variables and missingness, so transfer to the clinical-trial cohort remains unverified.
- No hyperparameters were tuned. No Polars migration has been performed.

## Phase 6 preparation

- Added `src/features_polars.py` and `notebooks/06_polars_feature_parity.ipynb`.
- The notebook compares raw values, ID ordering, nulls and all core and extended features for both supplied splits.
- Timing results are exploratory and may reflect filesystem caching.
- The pandas pipeline remains the modeling reference until parity is verified. No notebook cells have been executed by the assistant.

## Phase 6 review

- All five code cells completed without errors in the project environment.
- Raw values, null locations and patient ordering matched on the supplied train and placeholder test files.
- Core and extended features matched within the specified 1e-9 tolerances, with no reported differences.
- Single-run training feature construction took 1.68s pandas / 1.17s Polars for core and 1.43s pandas / 0.33s Polars for extended. These timings are indicative and may reflect caching and execution order.
- Adopt the Polars feature builder for new experiments. Retain the pandas reference and pandas model interfaces. Parity on supplied data does not guarantee all hidden records match.

## Phase 7 preparation

- Added `src/robustness.py` and `notebooks/07_robustness_ablation.ipynb`.
- The notebook uses Polars features and converts once at the modeling interface.
- Compare retrained Cox ablations and validation-only masks for safety/history counts, ECG and prior treatment. Include all-extended masking.
- Reuse the three Phase 5 split seeds and compare full-model scores to the Phase 5 reference.
- The notebook performs 75 Cox fits and saves per-seed scores and predictions under `experiments/phase07_robustness/`. The user will run it.
- Masking is a sensitivity experiment and cannot validate clinical-trial performance.

## Phase 7 review

- All six code cells completed without errors. All 75 Cox fits completed.
- Polars full-model scores matched Phase 5 on all three seeds to floating-point precision.
- Each seed has 45 fold/configuration scores. All OOF files contain 1,146 unique matching IDs and finite predictions.
- Mean C-index was 0.6084 for full Cox, 0.6086 without safety/history counts, 0.6081 without ECG, 0.6025 without prior treatment and 0.6031 for longitudinal features alone.
- Masking prior treatment at validation reduced mean C-index to 0.5984. Masking all extended features also yielded 0.5984. Masking ECG or safety/history counts had little effect in this experiment.
- Small differences among full and reduced variants do not establish superiority. Prior-treatment features appear useful observationally but are a transfer risk when unavailable.
- Keep a reduced-feature fallback and investigate robustness during controlled tuning. Synthetic masking cannot measure actual clinical-trial performance.

## Phase 8 preparation

- Added `src/tuning.py` and `notebooks/08_nested_cox_tuning.ipynb`.
- Compare longitudinal, longitudinal plus prior-treatment, and full compact Cox features.
- Select among four penalties using three inner folds. Evaluate on five outer folds and compare with a fixed 0.1 penalty.
- Score held-out predictions with and without prior-treatment masking. Save inner and outer scores, selected penalties and OOF risks under `experiments/phase08_nested_cox/`.
- The notebook performs 210 Cox fits. The user will run it. Feature candidates were informed by earlier experiments, so the assessment remains exploratory.

## Phase 8 review

- All seven code cells completed without errors or visible convergence warnings. The outputs contain 180 inner scores, 60 outer scores and 15 selected penalties.
- OOF predictions have 1,146 unique matching IDs and no nonfinite values.
- Mean outer C-index was 0.6111 for tuned full Cox, 0.6106 for longitudinal plus prior, and 0.6027 for longitudinal only. Fixed-penalty scores were 0.6051, 0.6038 and 0.5967 respectively.
- With prior features masked, tuned full and longitudinal-plus-prior scored 0.6013 and 0.6009. Longitudinal-only scored 0.6027 and was unaffected by prior masking.
- The largest tested penalty (1.0) was selected in 14 of 15 outer fits. Test stronger penalties in a limited follow-up because the optimum may lie beyond the grid.
- This nested assessment used one outer split seed. Feature sets were informed by earlier experiments. Gains remain exploratory and trial performance is unknown.

## Phase 9 preparation

- Added `notebooks/09_penalty_followup.ipynb` and extended the tuning helper with optional penalty settings. Phase 8 defaults remain unchanged.
- The follow-up compares penalties 0.3, 1, 3 and 10 with fixed penalty 1 across two outer split seeds.
- Three feature configurations use nested validation and missing-prior sensitivity checks.
- Up to 420 Cox fits are planned. Per-seed artifacts and settings will be saved under `experiments/phase09_penalty_followup/`.
- The user will run the notebook. Reused patients and earlier feature selection limit the independence of this assessment.

## Phase 9 review

- All six code cells completed without errors or visible convergence warnings.
- Both seeds have 180 inner scores and 60 outer scores. OOF files each contain 1,146 unique matching IDs and finite predictions.
- Fixed penalty 1.0 scored 0.6122 for longitudinal plus prior, 0.6114 for full and 0.6059 for longitudinal only. Nested tuned scores were 0.6087, 0.6098 and 0.6051 respectively.
- Fixed models with prior data masked scored 0.6039 for longitudinal plus prior and 0.6032 for full. Longitudinal only was unaffected at 0.6059.
- Full-model tuning selected 3.0 eight times and 1.0 twice. Penalty 10 was selected four times across the 30 configuration/fold/seed combinations.
- Fixed penalty 1.0 is a simple leading candidate on the observed cohort. The score differences are small, the seeds reuse patients, and trial performance remains unknown.
- Retain a reduced-feature fallback. Any submission strategy for missing prior data needs an explicit rule and validation.

## Phase 10 preparation

- Created `kaggle/10_submission_01_cox.ipynb` with embedded Polars feature and Cox preprocessing code.
- Submission 1 uses longitudinal plus prior-treatment features, fixed Cox penalty 1.0 and training-fitted missing-value handling.
- The notebook locates attached competition files dynamically and validates output IDs, columns and finite predictions.
- Kaggle dependencies, offline execution, runtime and committed output remain unverified. The user will run the notebook on Kaggle.
- Added `kaggle/10_submission_01_cells.md` as a copy-paste guide because the available upload form accepts models or datasets.

## Phase 10 first Kaggle run review

- Reviewed the downloaded `notebookd0dacf6f90.ipynb`. Its saved execution stopped at the first code cell with `ModuleNotFoundError: No module named 'lifelines'`.
- The downloaded notebook reports Internet disabled, accelerator none and a failed Papermill execution. Later cells did not execute. Its eight code cells match the prepared notebook.
- No submission output was produced in this failed run. The local environment uses lifelines 0.30.0.
- Next, configure Kaggle's Dependency Manager for lifelines, save a new version with Internet disabled and verify the committed output before submitting.

## Phase 10 — successful offline submission and next plan

- The Dependency Manager build failed on `autograd-gamma` build dependencies, leaving `lifelines` unavailable. Replaced the Kaggle fitting function with a SciPy Efron-ties, L2-penalized Cox implementation.
- The new notebook completed a clean offline CPU run and produced a validated `submission.csv`. The user reports a successful public score of **0.67**. The six visible predictions closely matched the earlier lifelines predictions.
- The user reports the leader at 0.84. The public leaderboard values were not independently verified in this review.
- Research and the next three-slot plan are recorded in `TOMORROW_PLAN.md`. No new model experiments have been run yet.

## Phase 11 preparation — compact feature audit

- Created `notebooks/11_compact_feature_audit.ipynb` with Markdown before each code cell.
- The notebook compares the existing predictor panel with a prespecified compact clinical panel and checks initial staging-day availability.
- It saves aggregate coverage and panel definitions under `experiments/phase11_feature_audit/`.
- The user will run the notebook. No model performance or trial-transfer results have been established in this phase.

## Phase 11 review — compact feature audit

- All six code cells completed in the project `.venv` using Python 3.14.7. The audit preserved 1,146 training patients and loaded eight linked tables.
- The existing panel contains 31 predictors and the proposed compact panel 38. No candidate was constant or entirely missing in the supplied training cohort.
- ECOG first, last and maximum were each available for 1,041 patients. The prior medication progression fraction was available for 264 of 1,146 patients. Questionnaire levels were available for 877–889 patients.
- Initial staging day was recorded for all patients and was negative relative to treatment start. The median was −1,207.5 days. This is a staging date offset and should not be treated as a confirmed diagnosis date.
- Aggregate coverage and panel definitions were saved under `experiments/phase11_feature_audit/`. No model was fitted and no trial performance was measured.
- Next, compare the two panels on matched patient folds, with separate feature-block ablations and training-fold preprocessing.

## Phase 12 preparation — compact panel validation

- Created `notebooks/12_compact_panel_validation.ipynb` with Markdown before each code cell.
- The notebook compares the baseline and compact panels with separate staging-day, prior-treatment and questionnaire ablations.
- It uses fixed-penalty Cox, matched five-fold splits across three seeds, fold-fitted preprocessing and a validation-only prior mask.
- Results and out-of-fold predictions will be saved locally under `experiments/phase12_compact_validation/`. The user will run the notebook before any candidate is selected.

## Phase 12 correction — missing-value masking

- The validation cell raised a pandas `LossySetitemError` when assigning NaN to integer prior-treatment columns.
- Changed the masking step to replace each column with a floating-point NaN column. The user will rerun validation.

## Phase 12 review — compact panel validation

- All seven code cells completed after the masking fix. All 75 fits produced finite scores. Three OOF files each contain 1,146 unique IDs in training order and finite predictions.
- Mean registry C-index was 0.6133 for baseline, 0.6186 for compact, 0.6205 for compact without questionnaires, 0.6133 without staging day and 0.6117 without prior treatment.
- Compact beat baseline on 12 of 15 paired folds. Compact beat its no-staging-day ablation on 14 of 15 folds, with mean paired gain 0.0053.
- The no-questionnaire panel exceeded compact by 0.0019 on average but won only 6 of 15 folds. One fold contributed a difference of 0.0364. The apparent lead warrants a stability check.
- Masked-prior scores were 0.6047 for baseline, 0.6115 for compact and 0.6131 for compact without questionnaires. Masking is a sensitivity test and does not measure trial performance.
- Results are exploratory and reuse the same registry patients. Next compare staging-day and questionnaire choices on prespecified fresh splits before selecting a Kaggle candidate.

## Phase 13 preparation — staging and questionnaire stability

- Created `notebooks/13_staging_qol_stability.ipynb` with Markdown before each code cell.
- Six configurations compare adding staging day to baseline and the compact panel with and without staging day and questionnaires.
- The notebook uses fixed-penalty Cox, three new five-fold splits and validation-only prior masking. It saves matched contrasts and local OOF predictions under `experiments/phase13_stability/`.
- The user will run the notebook. The new splits reuse registry patients and cannot establish trial performance.

## Phase 13 review — staging and questionnaire stability

- All seven code cells completed, with 90 unique finite fold/configuration scores. All three OOF files contain 1,146 unique matching IDs and finite predictions.
- Mean registry C-index was 0.6134 for baseline, 0.6184 for baseline plus staging, 0.6200 for compact and 0.6229 for compact without questionnaires.
- Adding staging day improved 13/15 baseline folds and 14/15 compact folds. Removing questionnaires beat compact on 8/15 folds.
- Masked-prior C-index was 0.6158 for compact without questionnaires. Trial performance remains unknown.
- Record Phase 13 in the public experiment log. Next compare regularized survival boosting against Cox on matched folds.

## Phase 14 preparation — survival boosting

- Created `notebooks/14_survival_boosting.ipynb` with Markdown before each code cell.
- Local XGBoost 3.5.0 imports successfully. The notebook compares baseline and compact Cox with shallow XGBoost `survival:cox` at fixed 250- and 500-round checkpoints.
- Three new five-fold splits use training-only preprocessing, right-censoring labels and validation-only prior masking. The notebook saves aggregate scores, parameters and local OOF predictions under `experiments/phase14_survival_boosting/`.
- The user will run the notebook. No boosting results or trial performance have been established.

## Phase 14 review — survival boosting

- All seven code cells completed. The 60 fold/configuration scores were unique and finite. All three OOF files contained 1,146 matching IDs and finite risks.
- Mean registry C-index was 0.6137 for original Cox, 0.6207 for compact Cox, 0.6288 for XGBoost at 250 rounds and 0.6283 at 500 rounds.
- XGBoost at 250 rounds beat compact Cox on 14 of 15 folds. It beat 500 rounds on 8 of 15 folds, with mean difference 0.0005.
- Masked-prior scores were 0.6184 and 0.6183 for the two boosting checkpoints. Trial performance remains unknown.
- Record the results in the experiment log. Next evaluate fixed rank blends on matched held-out folds before preparing a Kaggle candidate.

## Phase 15 preparation — fixed rank blends

- Created `notebooks/15_rank_blend_validation.ipynb` with Markdown before each code cell.
- The notebook compares fixed XGBoost weights of 0, 0.5, 0.75 and 1 against compact Cox using 250-round boosting. Ranks are calculated separately within each validation fold and masking scenario.
- Three new five-fold splits assess paired gains, component correlation and prior-masking sensitivity. Local outputs will be saved under `experiments/phase15_rank_blends/`.
- The user will run the notebook. No blend has been selected or submitted.

## Phase 15 review — fixed rank blends

- All seven code cells completed without errors. The 60 fold/weight scores are unique and finite. All three OOF rank files contain 1,146 unique matching IDs and finite values.
- On fresh seeds 31, 404 and 909, mean registry C-index was 0.6230 for Cox alone, 0.6297 for the 50/50 blend, 0.6292 for the 75/25 blend and 0.6270 for XGBoost alone.
- Both blends exceeded XGBoost alone on the mean (+0.0027 and +0.0022) and on prior-masked scores (0.6204 and 0.6195 vs 0.6165). Cox alone was behind on both. The 50/50 blend won 10 of 15 folds; the 75/25 blend won 12 of 15 with a smaller mean gain.
- Mean component Spearman correlation was 0.844, leaving partial complementarity. The two blend weights are close and neither is clearly dominant.
- Gains are small relative to seed variability, and the splits reuse registry patients. Trial performance remains unknown.
- Next, select the submission 2 candidate against the planned gates before any Kaggle run.

## Submission 2 preparation — XGBoost survival boosting

- Selected candidate A: XGBoost `survival:cox` alone on the 28-predictor compact panel without questionnaires, 250 rounds, seed 42, Phase 14 parameters. The 50/50 rank blend stays reserved for slot 3.
- Created `kaggle/16_submission_02_xgboost.ipynb` and the copy-paste guide `kaggle/16_submission_02_cells.md`.
- The embedded Polars feature pipeline and preprocessing match the locally verified Phase 14-15 implementation. No lifelines is used; XGBoost, Polars and scikit-learn are preinstalled in the Kaggle image.
- Preprocessing is fitted on all training patients and applied to the dynamically loaded test split. Output IDs, columns and finiteness are validated against the sample submission.
- Local evidence: registry C-index 0.6288 (Phase 14 seeds) and 0.6270 (Phase 15 fresh seeds); prior-masked 0.6184 and 0.6165. Trial performance remains unknown.
- The user will run Save & Run All offline on Kaggle and report the committed result before submission.

## Submission 2 review — XGBoost boosting

- The Kaggle run completed successfully offline on CPU and produced a validated `submission.csv`. The user reports a public score of **0.67**, identical to Submission 1 — no improvement. Extra decimal places were not recorded.
- Local registry evidence had predicted a gain of about +0.015 C-index over the Submission 1 model family (0.6270-0.6288 vs 0.6122). That gain did not move the public leaderboard.
- The public score is a stratified 35% aggregate over registry and trial patients, while local validation measures registry patients only. The unchanged score is consistent with limited trial-stratum improvement, public-leaderboard noise, or a combination.
- Two structurally different models (penalized Cox vs depth-2 boosting, local component Spearman 0.84) produced the same public score, suggesting the bottleneck is not model choice alone.
- Slot 2 is consumed without improvement. Submission 1 (0.67) remains the known best. Slot 3 (frozen blend) is held.
- Next, a thorough research phase to identify what limits the score and which changes are evidence-backed, before any further submission.

## Phase 16 review — diverse ranker lab

- Design and evidence base recorded in `docs/community_evidence.md`; tooling errors and prevention rules in `docs/error_log.md`. Notebook `notebooks/16_ranker_lab.ipynb` executed fully after five fixes.
- All 12 code cells completed. The 135 fold/member scores are finite and the three OOF rank files contain 1,146 unique matching IDs. Folds are stratified on event and follow-up-time quartile with fresh seeds 77, 333 and 888. The pair engine reproduced the documented 424,721 comparable pairs and matched competition_score to 1e-9 on random risks.
- Panels: P28 (28 predictors, the Submission 2 configuration as anchor), P28D (116, domain kept 88/93), P28DQ (119). Fifty-seven panel columns are prior-derived and masked in the sensitivity arm.
- Mean registry C-index: 0.6219 anchor, 0.6351 depth-2 XGBoost on P28D, 0.6331 stumps, 0.6402 balanced pair logistic, 0.6253 ETMart, 0.6298 ByDay, 0.6412 equal-weight five-member blend, 0.6414 four-member blend.
- Domain features added +0.0133 paired over the anchor (12/15 folds), exceeding the documented +0.0060. The documented stumps gain over depth-2 did not replicate on these settings (−0.002, 6/15). QoL composites were neutral (−0.001, 6/15); the QoL arm is dropped.
- Prespecified gates: G1 passed (mean Spearman vs anchor 0.790–0.825); G2 passed (blend 0.6412 vs anchor 0.6219, 14/15 folds); G3 failed (masked-prior blend 0.6111 vs anchor 0.6164).
- The G3 failure is informative: domain-panel tree members depend heavily on prior-treatment columns (depth-2 masked drop −0.040 vs anchor −0.006) and equal-weight blending inherits that. The pair logistic alone beat the anchor on every axis, including prior-masked (0.6223), stress (0.6498) and pseudo-trial (0.6428).
- Next: Phase 17 prespecifies pair-logistic-centric candidates on fresh splits with prior masking as a primary criterion, then decides the Submission 3 configuration. Results remain exploratory on reused registry patients; trial performance is unknown.

## Phase 17 preparation — candidate evaluation

- Created `notebooks/17_candidate_eval.ipynb`, reusing the verified Phase 16 machinery verbatim on fresh unused seeds 101, 271 and 919.
- Three prespecified candidates against the Submission 2 anchor: the pair logistic alone, an equal-weight pair-logistic + ETMart blend, and the Phase 16 four-member blend.
- The decision rule is fixed before running: a candidate passes only if its mean plain C and mean prior-masked C both reach the anchor's; among passers the highest mean plain C is selected; otherwise the slot is held. The rule, candidate list and outcome are saved to `decision.json`.
- Expected 75 model fits plus two blends, about five to eight minutes. Artifacts save under `experiments/phase17_candidate_eval/`.
- The user will run the notebook. No candidate has been selected or submitted.

## Phase 17 review — candidate evaluation

- All 12 code cells completed on fresh seeds 101, 271 and 919. The 105 fold/member scores are finite and the three OOF files contain 1,146 unique matching IDs. The pair engine reproduced 424,721 comparable pairs and matched the competition scorer to 1e-9.
- Mean registry C-index: 0.6429 for the four-member blend, 0.6428 for the pair logistic, 0.6427 for the pair-logistic + ETMart blend, 0.6324 ByDay, 0.6323 stumps, 0.6293 ETMart and 0.6288 for the anchor.
- Prespecified rule outcome: the pair logistic and blend_pe passed both the plain and prior-masked criteria; blend_noxgb4 failed masking (0.6127 vs anchor 0.6183), replicating the Phase 16 mechanism. The highest plain mean among passers selected the pair logistic; its 0.0001 margin over blend_pe is within noise and the rule was not revisited.
- The pair logistic replicated from Phase 16 (0.6402 to 0.6428) with the lowest seed variance of any member (0.0017) and beat the anchor on all four axes: plain, prior-masked (0.6216 vs 0.6183), stress (0.6511 vs 0.6322) and pseudo-trial (0.6457 vs 0.6311).
- Descriptive nuance: the pair logistic beat the anchor on 10 of 15 folds while blend_pe won 13 of 15; the mean edge is carried by larger wins on some folds.
- Submission 3 candidate: the pair logistic alone on the P28D panel (116 predictors, balanced l2 0.30). It is deterministic and uses only numpy, scipy, scikit-learn and polars — the simplest offline Kaggle candidate to date.
- Selection on reused registry patients cannot establish trial performance; the masked, stress and pseudo-trial axes are local proxies, not measurements.

## Submission 3 review — balanced pair logistic

- The Kaggle run completed successfully offline on CPU with the deterministic model and produced a validated `submission.csv`. The user reports the public score is again **0.67** — the third consecutive identical public score.
- Local evidence had predicted +0.014 registry C over the Submission 2 anchor (0.6428 vs 0.6288 on fresh seeds under the prespecified rule). The public board did not move.
- Three structurally different submissions (SciPy penalized Cox, XGBoost boosting, pairwise logistic) with local registry C ranging 0.6122 → 0.6428 all printed 0.67. The two-decimal stratified public aggregate (35% subset, half trial patients) appears insensitive to registry-only gains of this size; the trial stratum is the plausible bottleneck and cannot be measured locally.
- The self-imposed three-slot discipline is exhausted. The 0.67 public score is the recorded competition result; the local validation artifacts remain the primary research output.
- Options for further work, none guaranteed: a reversed-order probe to decompose our own public score into registry and trial halves (costs one submission of the daily allowance), study of the trial-transfer choices in the 0.71-0.73 public recipes, or completing the portfolio as is. Awaiting the user's direction.

## Probe results — score decomposition

- The registry-reversed probe of the Submission 3 pipeline printed **0.53** on the public board. The downloaded committed run is stored at `kaggle/probe-score-decomposition.ipynb` (gitignored); its saved outputs show a clean run with registry 3 / trial 3 placeholders detected and a validated 6-row submission.
- With Submission 3's 0.67: registry C = 0.67 - 0.53 + 0.5 = **0.64** and trial C = 0.67 + 0.53 - 0.5 = **0.70**, each within about 0.01 given the two-decimal board.
- The local registry validation (0.6428 mean OOF C) matched the hidden-test registry half within 0.01 — the fold harness is an honest estimator of registry performance, and the stress (0.6511) and pseudo-trial (0.6457) proxies were conservative against the actual trial C of 0.70.
- Against published references (Rank-1 decomposition: registry 0.66, trial 0.76), the trial stratum carries the larger gap (about 0.06 on trial C, about 0.03 on the aggregate) and the registry stratum the smaller one (about 0.02, about 0.01).
- The normal Submission 3 version must be re-submitted so the board keeps the real entry; the probe consumed one of the day's three slots as a measurement.
- Next: the decomposition indicates the trial-transfer arm. Candidate directions: study the trial-specific choices in the Apache-2.0 0.71-0.73 recipes (per-study components, trial feature menus without maxima, within-STUDYTYPE ranking), plus the locally measurable registry-side gains from richer visit-trajectory summaries. Trial changes are structural judgments; they cannot be validated locally.

## Trial-transfer study (30 December 2026)

- Study of the trial-specific mechanisms in the 0.71-0.73 public cluster completed; findings recorded in `docs/trial_transfer_study.md`.
- Decisive finding: the public leaderboard top (~0.80-0.84) is a leaderboard-inversion artifact. leoprovorov's 0.80 notebook rebuilds about 285 public recipes and infers hidden-test outcomes from the printed scores with an exact Gibbs sampler, then re-orders patients to maximize expected public concordance. The author states the gain "belongs to the public-board patients, not to a better medical model"; the honest model rankings score 0.73-0.74 and the private board is expected to score clearly lower. This technique is not used here; the legitimate frontier remains 0.71-0.73 aggregate.
- Target arithmetic: aggregate 0.70 requires trial C about 0.76 at the current registry 0.64 (or 0.66/0.74). Published trial saturation is about 0.76-0.78.
- Evidence-ranked trial mechanisms: (1) SurvivalPFN as a trial-facing member (AlekseiProvorov's Day-100 recipe via prvsiyan's re-implementation; Apache 2.0; offline Kaggle datasets verified: leoprovorov/survivalpfn-v01-offline 75.6 MB, sid0sid/novartis-offline-kit 515 MB; local validation needs a torch-CPU + survivalpfn install - user decision pending); (2) within-STUDYTYPE rank blending with per-study assembly (metric-aligned; mechanism validated in Phases 15-17); (3) schedule-invariant feature menus (ECOG max excluded under visit inflation; locally testable via the stress axis); (4) diverse equal-weight blending (helps only when members disagree).
- Registry-side headroom is small (0.64 vs published 0.66-0.68) with no high-confidence lever; deprioritized.
- Proposed Phase 18 with prespecified gates is recorded in the memo; awaiting the user's decision on the local SurvivalPFN dependency.

## Phase 18 preparation — trial-transfer validation

- Environment verified by the user: torch 2.16.0+cpu, survivalpfn imports, existing stack intact. Created `notebooks/18_trial_transfer.ipynb` and `SurvivalPFNRanker` in `src/rankers.py`.
- Fresh seeds 11, 211 and 311. Members: the pair-logistic anchor on P28D, the schedule-invariant variant on P28DS (ECOG max and e_ge1 removed per the published trial-menu rationale), and SurvivalPFN on median-imputed raw P28D values with Day-99-landmark times and median/RMST rank-average risk, following prvsiyan's re-implementation.
- Two equal-weight within-fold blend candidates. The prespecified decision rule is printed in the settings cell: pass = plain >= anchor AND masked >= anchor AND complete-records C >= anchor - 0.005; a blend is preferred over the best single member only if it matches or beats its plain C and their mean Spearman is at most 0.88.
- Measurement correction: Phase 16-17 `stress_c` is relabeled `cr_c`. The trial_shift visit-count inflation is inert for panels excluding n_days and TOTALS columns, so those scores were complete-records-subset C all along; the numbers are unchanged and the inert shift block is dropped.
- Expected about 45 model fits (30 fast, 15 SurvivalPFN), roughly five to ten minutes. The first SurvivalPFN run downloads the Apache-2.0 checkpoint (~75 MB, cached outside the repo) and verifies prvsiyan's SHA-256.
- Artifacts save under `experiments/phase18_trial_transfer/`. The user will run the notebook.

## Phase 18 review — trial-transfer validation

- All 12 code cells completed on fresh seeds 11, 211 and 311. The smoke test passed with the checkpoint SHA-256 match (prvsiyan's published hash); the 75 fold/member scores are finite and the three OOF files are valid.
- The anchor replicated at 0.6463 plain (Phase 17: 0.6428; Phase 16: 0.6402) — stable across a third split family.
- The schedule-invariant variant (P28DS, ECOG max and e_ge1 removed) cost −0.0017 plain and −0.0012 masked (2/15 wins): the maximum statistic carries nearly nothing on registry and removing it is cheap. It failed the prespecified plain and masked gates regardless.
- SurvivalPFN (0.6090 plain, 0.5705 masked) was the weakest member tested in any phase and did genuinely disagree (Spearman 0.71-0.72 vs the pair logistic), but disagreement with worse accuracy is noise, not signal. Both blends containing it fell below the anchor on every axis (−0.004 to −0.009 plain).
- Prespecified decision: **no candidate passed; the slot is held.** Rule and outcome are recorded in `experiments/phase18_trial_transfer/decision.json`.
- Interpretation: the locally testable trial-transfer hypothesis space is now exhausted — diverse blends (Phases 16-17), SurvivalPFN membership (Phase 18) and the schedule-invariant panel (Phase 18) all failed their gates. The only confirmed lever remains the domain-feature extension already in the anchor (+0.0133, Phase 16).
- Strategic position: the registry side is measured and calibrated within 0.01 of the hidden test; the trial side is saturated near 0.76 across published work and unmeasurable here; the public board is topped by leaderboard-inversion artifacts. Recommendation: complete the portfolio; spend no further submission slot without evidence that clears a gate. Awaiting the user's decision.

## Phase 19 review — kernel pairwise replication (independent-model experiment)

- The kernel/Nyström track ran under the independent model's mission (`notebooks/19_kernel_pairwise.ipynb`, fresh seeds 19, 1907, 2607). Its first run failed at cell 7 on pandas 3 dtype strictness when masking int64 count columns; fixed with the Phase 12 float-column pattern plus a diagnostic that identified `PriorMED_n_records`, `PriorRAD_n_records` and `PriorSUR_n_records` as int64 (error-log E5 extension). Settings and gates were frozen before fitting and the fix touched no prespecified value.
- Results: kernel (Nystroem-RBF 256 components + pair logistic) 0.6121 plain vs anchor 0.6443 — mean paired gain −0.0321, 0/3 seed families positive, masked delta −0.0253, cr delta −0.0410, component Spearman 0.709. Genuine disagreement with much worse accuracy is noise, the second occurrence of the Phase 18 pattern.
- All four prespecified single-kernel gates failed; the blend was correctly skipped (`blend_also_requires_all_single_gates`). Decision saved: `hold_no_candidate_passed`.
- Interpretation: the community +0.0109 kernel gain was kernel over ridge Cox; our anchor is already a pairwise model, so the replication tested a contrast the project had passed. It did not replicate here, consistent with the independent review's zero-budget expectation and the general pattern that community fold gains do not transfer.
- The anchor replicated a fourth time: 0.6402 / 0.6428 / 0.6463 / 0.6443 across four independent seed families.
- Strategic position: two consecutive rounds of gated experiments (Phase 18 SurvivalPFN and schedule-invariance; Phase 19 kernel pairwise) failed their prespecified gates. No locally verifiable candidate with a credible chance of beating the 0.67 public floor exists at this time. Recommendation stands: complete the portfolio and hold the submission slot.

## Phase 20 preparation — compact clinical recipe replication

- Prepared `notebooks/20_compact_recipe_replication.ipynb` to independently test the publicly documented compact clinical Cox/XGBoost v3 variant B against the Phase 17 pair-logistic P28D anchor on matched, fresh registry folds. The external author's public 0.70 is self-reported; this is not evidence of a guaranteed gain.
- Frozen candidate: 123-feature variant B; Breslow Cox L2=5; three XGBoost `survival:cox` model seeds, depth 2, 226 rounds; 0.1/0.9 Cox/XGBoost within-fold rank blend. The notebook asserts the reported panel width and fails before fitting on a data/feature-definition mismatch.
- Split seeds: 1601, 1602, 1603. Prespecified pass rule: mean paired plain-C gain >= +0.003; positive plain gain in at least 2/3 seed families; mean prior-masked and trial-like-slice gains each >= -0.002. Undefined required scores mean hold. No leaderboard tuning.
- Validation views are registry C, prior-masked registry C, and the fixed ECOG/regimen/administratively censored trial-like registry slice. The slice is a proxy, not trial validation. No model fits have been run by the assistant; the user runs the notebook and returns saved outputs for review.

## Phase 20 review — compact clinical recipe replication

- The user-run notebook completed all 7 code cells with no error outputs. The 123-predictor panel assertion and numerical gradient check passed; all 30 paired fold/model scores were finite.
- Artifact audit confirmed 3 seed summaries and 3 OOF files, each with 1,146 unique IDs and finite prediction columns. Recomputed paired gains match the saved summary and decision.
- The candidate failed every prespecified gate: mean plain gain −0.019921 (positive in 0/3 seed families), prior-masked gain −0.025691, and trial-like proxy gain −0.020487. The saved decision is `hold_no_candidate_passed`.
- No Kaggle submission was prepared or made. The external recipe's reported public score did not replicate as a local registry gain; the trial-like slice remains a registry proxy, not trial validation. Keep the existing 0.67 entry and hold the slot.

## Phase 21 preparation — alias-harmonized burden features

- New lead: an exact-competition public repository describes replacing sparse SOC/ATC code fields with broader family sums and active-code counts, plus a combined therapy count. Its README reports public 0.69, but the saved result JSON contains only local CV metrics (ensemble mean 0.6411) and no verifiable Kaggle submission reference; the repository has no license file. Do not copy its code or treat the score as verified.
- Independent local schema audit: 263 sparse-code family columns were found in the raw patient table; 59 were zero throughout the 1,146 registry training rows. Three of those columns were nonzero in the six-row test placeholder, all on `STUDYTYPE=1` placeholder rows. `THERAPY5` was zero in training and nonzero in the placeholder. The six-row file cannot establish hidden-test prevalence or trial outcomes.
- The current P28D anchor excludes those sparse code families and `THERAPY5`; it also excludes the supplied SAE/CTC/MH/CM totals. Phase 21 adds those four totals plus eight fixed family summaries (sum and active-code count for SAE SOC, CTC SOC, MH SOC, and concomitant-medication ATC) and `THERAPY1..5` sum: 13 candidate predictors added to the 116-feature anchor.
- Frozen comparison: paired `LinePairs(l2=0.30, balance=True)` anchor and candidate, re-estimated on identical five-fold event-by-follow-up-quartile splits with fresh seeds 5301, 5302 and 5303. Gate: mean plain gain >= +0.003; positive plain gain in at least 2/3 seed families; mean prior-masked and trial-like-proxy gains each >= -0.002; any undefined required score means hold.
- Prepared `notebooks/21_alias_burden_features.ipynb`. It uses training registry rows only, keeps supplied totals separate from sparse summaries, and records artifacts under ignored `experiments/phase21_alias_burden/`. No model fits have been run by the assistant. A pass would justify review of an offline candidate, not guarantee a public score or trial improvement.

## Phase 21 review — alias-harmonized burden features

- The user-run notebook completed all 6 code cells with no error outputs. Section 3 initially failed because the full joined `anchor_frame` already contained the event-total columns; the candidate now selects `anchor_columns` before joining the four totals and nine aggregate features. The rerun completed successfully.
- Artifact audit confirmed 30 finite fold/model scores (15 per model), three matching seed summaries, and three OOF files with 1,146 unique IDs and finite predictions. Recomputed gains match `decision.json`.
- Prespecified result: mean plain gain −0.001275, positive in 1/3 seed families; mean prior-masked gain −0.002377; mean trial-like proxy gain −0.003359. All four gate criteria failed. Decision: `hold_no_candidate_passed`.
- No Kaggle candidate was prepared or submitted; the reported 0.67 entry remains the best known submission. The trial-like axis is a registry proxy, not trial validation.

## Phase 22 preparation — interval-hazard rank blend

- Current next experiment: evaluate the unimplemented pooled person-period interval-hazard learner listed in the community evidence as a complementary ranker. No implementation or result was found in the project model code; prior Phases 16–21 do not report this learner.
- Frozen candidate: 50/50 within-fold percentile-rank blend of a freshly refit P28D `LinePairs(l2=0.30, balance=True)` anchor and a fixed `HistGradientBoostingClassifier` pooled discrete-time hazard model. Hazard intervals are 90 days through a fixed 1,800-day post-landmark horizon; use negative restricted mean survival time as higher-is-earlier risk. The aggregate training follow-up audit found a maximum of 2,416 days; only 103/1,146 patients had follow-up at or beyond day 1,800 and four events occurred later, so the horizon avoids unsupported long-tail extrapolation.
- Matched five-fold event-by-follow-up-quartile splits use fresh seeds 6201, 6202 and 6203. Fit preprocessing within each training fold. Report plain registry C, the existing prior-masked sensitivity, and the fixed trial-like registry proxy (ECOG first <=1 or missing; THERAPY2=1; censor at day 1155).
- Frozen gate: mean paired plain gain >= +0.003; positive plain gain in at least 2/3 seed families; mean prior-masked and trial-like-proxy gains each >= -0.002; any undefined required score means hold. Do not tune on the public leaderboard.
- Prepared `notebooks/22_interval_hazard.ipynb`; artifacts will be local under ignored `experiments/phase22_interval_hazard/`. No fits have been run by the assistant. Only a gate pass would justify preparing a Kaggle candidate; it would not establish trial performance or guarantee a public score above 0.67.

## Phase 22 review — interval-hazard rank blend

- The user-run notebook completed all 6 code cells without errors. Audit confirmed 45 finite fold-score rows (15 per model), three matching seed summaries, and three OOF files with 1,146 unique IDs and finite predictions. Recomputed results match the saved `decision.json`.
- Mean paired plain gain was **+0.001052** (positive in 2/3 seed families), prior-masked gain **−0.008250**, and trial-like registry-proxy gain **−0.002708**. The frozen gate failed 3 of 4 criteria; the saved decision remains `hold_no_candidate_passed`. The proxy is not trial validation.
- Component means: P28D pair-logistic anchor **0.643517**, interval-hazard **0.633710**, and 50/50 blend **0.644569** on plain registry C. The small plain gain did not offset the materially worse masked and proxy results.
- At the user's explicit direction, prepared `kaggle/22_submission_04_interval_hazard.ipynb` as a judgment-only exploratory Submission 4 despite the failed gate. The user reports the Kaggle submission scored **0.68**, above the prior best **0.67**. The attached output snapshot did not contain execution output, so the run/version has not been independently audited here; record the score as user-reported, not as proof the local gate predicts public performance.
- The user reports Kaggle allows up to three submissions per day and selects the best two for final scoring. This replaces the earlier self-imposed three-submission lifetime limit; use slots for distinct candidates, not as a daily quota.

## Phase 23 preparation — censored-time AFT complementarity

- New candidate: XGBoost `survival:aft`, not previously evaluated locally. Unlike the tested `survival:cox` objective and Phase 22's pooled discrete-time hazard, AFT models censored time intervals directly. The official XGBoost guide documents lower/upper bounds and `+inf` upper bounds for right censoring: https://xgboost.readthedocs.io/en/stable/tutorials/aft_survival_analysis.html.
- Compare AFT alone and a fixed 50/50 within-fold percentile-rank blend of AFT with the Phase 22 Submission 4 recipe (pair logistic + interval hazard). Re-estimate the incumbent on the same folds; do not compare to OOF scores borrowed from previous phases.
- Use P28D's 116 predictors and matched five-fold event-by-follow-up-quartile splits with fresh seeds 7301, 7302 and 7303. Convert event/censor times to post-Day-99 durations; events use `[duration, duration]`, censored rows `[duration, +inf)`. Use the Phase 14 shallow XGBoost settings (`max_depth=2`, `eta=0.03`, `min_child_weight=10`, `lambda=5`, `max_bin=64`, `nthread=4`, 250 rounds) with `survival:aft`, normal loss and scale 1.2; risk is negative predicted survival time. Fit preprocessing within each training fold.
- Frozen candidate gate: mean paired plain-C gain >= +0.002 over the re-estimated Submission 4 blend; positive plain gain in at least 2/3 seed families; mean prior-masked and trial-like-proxy gains each >= -0.002; undefined required scores mean hold. Also report AFT/anchor OOF rank correlation to distinguish a useful ensemble member from redundant disagreement.
- Intended candidates if supported: AFT alone and equal-rank AFT + Submission 4 blend. These are distinct model hypotheses for the reported daily submission allowance; a third slot is reserved for a separately validated candidate, not a weight tweak. Local AFT results cannot establish trial performance or guarantee a public increase.
- Prepared `notebooks/23_aft_complementarity.ipynb` and added a fixed `XGAFT` ranker to `src/rankers.py`. The notebook uses fresh seeds 7301/7302/7303 and remains blocked on a gate pass before any Kaggle submission is prepared.

## Phase 23 review — censored-time AFT complementarity

- User-run notebook completed all 6 code cells; execution counts 1–6 are present and no error outputs are saved.
- Artifact audit: 45 fold-score rows, 6 seed/candidate summary rows, and three OOF rank files with 1,146 finite rows each; `decision.json` matches the frozen gate.
- AFT alone: mean plain gain −0.003804, masked gain −0.008131, trial-like gain +0.001005, positive plain seed families 0/3. Hold.
- Fixed 50/50 AFT/incumbent blend: mean plain gain +0.001221, masked gain −0.001076, trial-like gain +0.003037, positive plain seed families 3/3. It met sensitivity/proxy and seed-count criteria but missed the required mean plain gain of +0.002.
- Decision for both candidates: `hold_no_candidate_passed`. At Phase 23 review no Kaggle candidate was prepared. The user later explicitly requested a Submission 5 candidate; its preparation is recorded below as an exploratory override. This result does not change the user-reported public 0.68 observation or establish trial performance.

## Phase 24 preparation — within-landmark clinical trends

- New independent hypothesis: robust elapsed-time-normalized slopes from repeated ECOG and vital-sign measurements during days 0–99.
- Minimum evidence rule: at least three distinct observed days after same-day collapse (ECOG worst grade; vital signs median). Emit slopes per 100 elapsed days only; exclude visit counts, schedule-derived features, and questionnaire slopes.
- Candidate: P28D `LinePairs(l2=0.30, balance=True)` plus the fixed trend block, compared with the freshly re-estimated P28D anchor on identical folds.
- Fresh split seeds: 7401, 7402 and 7403. Frozen gate: mean paired plain gain >= +0.003, positive plain gain in at least 2/3 seed families, mean prior-masked gain >= -0.002, mean trial-like registry-proxy gain >= -0.002, and finite required scores.
- Notebook: `notebooks/24_clinical_trends.ipynb`. The Section 5 encoded-feature mismatch was fixed by fitting separate fold-safe preprocessors for the anchor and trend panels.

## Phase 24 review — within-landmark clinical trends

- User-run notebook completed all 6 code cells, execution counts 1–6, with no error outputs.
- Artifact audit: 30 finite fold-score rows (10 per seed), 3 seed summaries, and three OOF files with 1,146 finite patient predictions each. Recomputed summary values match `decision.json`.
- Trend candidate mean plain gain was **+0.000605**, positive in 2/3 seed families; mean prior-masked gain was **+0.000442** and trial-like registry-proxy gain **+0.000556**.
- The candidate missed the frozen mean plain-gain threshold of +0.003. Decision: `hold_no_candidate_passed`. No Kaggle candidate was prepared. The proxy is not trial validation; the results do not establish a public score above the user-reported 0.68.

## Submission 5 preparation — AFT blend (exploratory override)

- At the user's explicit direction, prepared `kaggle/23_submission_05_aft_blend.ipynb` using the exact Phase 23 50/50 rank blend of AFT and the re-estimated incumbent recipe. This equals 50% AFT, 25% pair logistic and 25% interval hazard after within-study ranking.
- Phase 23's local blend gained +0.001221 plain registry C (3/3 positive seed families), below its frozen +0.002 threshold. The gate remains failed; this is not a pass or a score prediction.
- The user reports running and submitting the notebook; Submission 5 scored **0.68**, tying Submission 4 without improving the displayed score. The attached `output.json` snapshot was empty, so record this as user-reported rather than independently audited. The local gate remains failed and no trial-performance inference follows.
