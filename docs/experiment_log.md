# Experiment log

## Phase 5 — Repeated baseline comparison

**Question** — How do penalized Cox and CatBoost survival models compare across clinical feature sets?

Five-fold patient-level validation was repeated with seeds 42, 123 and 2026. Each configuration used the same splits and training-fold preprocessing. The table reports the mean of the three seed-level fold means.

| Configuration | Mean registry C-index |
|---|---:|
| Cox, extended compact | 0.6084 |
| Cox, longitudinal | 0.6031 |
| Cox, baseline | 0.5989 |
| CatBoost, extended compact | 0.5959 |
| CatBoost, longitudinal | 0.5888 |
| CatBoost, baseline | 0.5824 |

The extended Cox configuration led on these splits. This supported further feature ablation and regularization experiments.

## Phase 7 — Feature ablation

**Question** — Which extended features contribute to registry ranking?

| Cox configuration | Mean registry C-index |
|---|---:|
| Full compact | 0.6084 |
| Without safety and history counts | 0.6086 |
| Without ECG | 0.6081 |
| Without prior treatment | 0.6025 |
| Longitudinal only | 0.6031 |

These comparisons used the original Cox penalty of 0.1. Masking prior-treatment features in validation reduced the full model's mean to 0.5984. The results motivated a closer look at prior-treatment availability.

## Phase 9 — Penalty follow-up

**Question** — Does stronger regularization or nested penalty selection improve the Cox baseline?

Two repeated five-fold splits compared a fixed penalty of 1.0 with penalties selected in inner folds.

| Feature set | Fixed penalty | Nested tuning | Fixed, prior masked |
|---|---:|---:|---:|
| Longitudinal plus prior | 0.6122 | 0.6087 | 0.6039 |
| Full compact | 0.6114 | 0.6098 | 0.6032 |
| Longitudinal only | 0.6059 | 0.6051 | 0.6059 |

The fixed longitudinal-plus-prior model was the leading simple candidate on these registry splits. Masking prior features at validation reduced its score. This does not establish how the model performs on trial patients.

## Interpretation

The experiments reused the same registry patients, and earlier results informed later feature choices. Differences are exploratory. Repeated splits do not provide independent samples, and the study-specific competition score cannot be estimated locally from registry labels alone.

Public leaderboard scores and local validation use different evaluation populations.

## Submission 01 — Offline Cox baseline

**Decision** — Use the fixed-penalty longitudinal-plus-prior Cox model as the first Kaggle baseline.

The notebook used SciPy optimization with an L2 penalty of 1.0 and Efron handling of tied events. Preprocessing was fitted on the training patients. The successful offline CPU run produced a validated `submission.csv` and a reported public score of **0.67**.

The initial lifelines installation failed during the offline dependency build. The SciPy implementation removed that dependency and closely matched the earlier predictions on the six visible placeholders. Agreement on those placeholders is a limited check, not evidence of hidden-cohort performance.

**Next question** — Can a compact clinical feature set improve ranking across study settings? Registry validation can guide comparisons, while trial performance remains unknown locally.

## Phase 11 — Compact feature audit

Notebook reference — `11_compact_feature_audit.ipynb` (local working notebook).

The audit compared the 31-predictor baseline with a 38-predictor compact panel. ECOG summaries were available for 1,041 of 1,146 registry patients. The prior medication progression fraction was available for 264 patients.

Initial staging day was recorded for every patient and preceded treatment start. Its median was −1,207.5 days relative to treatment start. The field describes initial staging and should not be assumed to be the diagnosis date.

## Phase 12 — Matched panel validation

Notebook reference — `12_compact_panel_validation.ipynb` (local working notebook).

**Question** — Do staging day, prior treatment and questionnaire summaries contribute to registry ranking?

Five configurations were evaluated on the same five-fold splits across three seeds. The table reports mean fold C-index and wins against the baseline on 15 matched folds.

| Configuration | Mean C-index | Wins vs baseline | Prior masked C-index |
|---|---:|---:|---:|
| Baseline | 0.6133 | — | 0.6047 |
| Compact | 0.6186 | 12/15 | 0.6115 |
| Compact without questionnaires | 0.6205 | 10/15 | 0.6131 |
| Compact without staging day | 0.6133 | 9/15 | 0.6061 |
| Compact without prior treatment | 0.6117 | 7/15 | 0.6117 |

Compact exceeded its no-staging-day ablation on 14 of 15 folds, with a mean paired gain of 0.0053. The no-questionnaire panel had the highest mean but beat compact on only 6 of 15 folds. One fold contributed a difference of 0.0364.

The next check uses fresh split assignments to test staging-day and questionnaire choices. The same patients are reused, and masking cannot establish performance in the clinical-trial cohort.

## Phase 13 — Staging and questionnaire stability

Notebook reference — `13_staging_qol_stability.ipynb` (local working notebook).

Six configurations were evaluated across five folds and three new seeds. All 90 fits completed. The table reports mean registry fold C-index.

| Configuration | Mean C-index | Prior masked C-index |
|---|---:|---:|
| Compact without questionnaires | 0.6229 | 0.6158 |
| Compact | 0.6200 | 0.6115 |
| Baseline plus staging day | 0.6184 | 0.6106 |
| Compact without questionnaires or staging day | 0.6174 | 0.6103 |
| Compact without staging day | 0.6145 | 0.6070 |
| Baseline | 0.6134 | 0.6053 |

Adding staging day to baseline improved 13 of 15 matched folds, with a mean gain of 0.0050. In the compact panel, staging day improved 14 of 15 folds with and without questionnaires. Removing questionnaires improved 8 of 15 folds, with a mean gain of 0.0029.

The compact panel without questionnaires is a candidate for further comparison. These splits reuse the registry patients and cannot establish trial performance. The next experiment compares survival boosting with Cox on matched folds.

## Phase 14 — Survival boosting

Notebook reference — `14_survival_boosting.ipynb` (local working notebook).

XGBoost used the `survival:cox` objective, depth 2, learning rate 0.03 and fixed checkpoints of 250 and 500 rounds. The compact panel excluded questionnaires. Cox and boosting were evaluated on the same five-fold splits across three seeds.

| Configuration | Mean registry C-index | Prior masked C-index | Wins vs compact Cox |
|---|---:|---:|---:|
| Original Cox | 0.6137 | 0.6040 | 3/15 |
| Compact Cox | 0.6207 | 0.6102 | — |
| XGBoost, 250 rounds | 0.6288 | 0.6184 | 14/15 |
| XGBoost, 500 rounds | 0.6283 | 0.6183 | 13/15 |

The 250-round checkpoint exceeded compact Cox by 0.0081 on average. It exceeded the 500-round checkpoint by only 0.0005 and won 8 of 15 paired folds. Both checkpoints merit consideration in a fixed-blend comparison.

All 60 fold/configuration scores were finite. The three local OOF files contained matching patient IDs and finite predictions. Repeated registry splits cannot establish trial performance. The checkpoints were compared on the same folds, so selecting one introduces some optimism.

## Phase 15 — Fixed rank blends

Notebook reference — `15_rank_blend_validation.ipynb` (local working notebook).

**Question** — Does a fixed rank blend of compact Cox and 250-round XGBoost improve registry ranking over either component?

The compact panel excluded questionnaires. Cox used fixed penalty 1.0. Blends combined within-fold percentile ranks with frozen XGBoost weights of 0, 0.5, 0.75 and 1.0 on three fresh five-fold splits (seeds 31, 404, 909).

| XGBoost weight | Mean registry C-index | Prior masked C-index | Wins vs XGBoost alone |
|---|---:|---:|---:|
| 0.00 (Cox only) | 0.6230 | 0.6147 | 5/15 |
| 0.50 | 0.6297 | 0.6204 | 10/15 |
| 0.75 | 0.6292 | 0.6195 | 12/15 |
| 1.00 (XGBoost only) | 0.6270 | 0.6165 | — |

Mean component Spearman correlation was 0.844. Both blend weights beat XGBoost alone on the mean and on prior-masked scores, and each blend was at least as good as XGBoost alone on every seed. The 50/50 weight had the larger mean gain; the 75/25 weight won more individual folds. The difference between the two blend weights is within noise.

All 60 fold scores were finite and the three local OOF rank files contained matching patient IDs. The blend gain is small, the splits reuse registry patients, and masking cannot establish trial performance. A frozen weight must be chosen before any Kaggle use, or the blend slot held.

## Submission 2 — XGBoost survival boosting

**Decision** — Use shallow XGBoost `survival:cox` (250 rounds, depth 2, fixed Phase 14 parameters) on the 28-predictor compact panel without questionnaires as the second Kaggle candidate.

Notebook reference — `16_submission_02_xgboost.ipynb` (local working copy; committed run on Kaggle).

Local validation supported the candidate: mean registry C-index 0.6288 (seeds 21/202/777) and 0.6270 (fresh seeds 31/404/909), beating compact Cox on 14 of 15 matched folds. Prior-masked scores were 0.6184 and 0.6165.

The offline Kaggle run completed without lifelines and produced a validated `submission.csv`. The reported public score was **0.67, identical to Submission 1**. The +0.015 registry improvement did not translate into a public-leaderboard improvement.

The public leaderboard is a stratified 35% aggregate across registry and trial patients, so registry-only gains need not move it. Two structurally different models producing the same score suggests the bottleneck is not model choice alone. Trial-stratum performance remains unmeasured locally. A research phase is required before any further submission slot is used.

## Phase 16 — Diverse ranker lab

Notebook reference — `16_ranker_lab.ipynb` (local working notebook). Evidence base — `docs/community_evidence.md`.

**Question** — Do diverse ranker families and the domain-feature extension improve registry ranking, and does an equal-weight blend hold under prior masking?

Event x follow-up-quartile stratified five-fold splits on fresh seeds 77, 333 and 888, with training-fold preprocessing. Each fold was scored four ways: plain C, prior-masked C (57 panel columns), stress C (complete-record patients under protocol-like visit counts) and pseudo-trial C (entry-eligible patients). The pair engine reproduced the documented 424,721 comparable pairs and matched the competition scorer to 1e-9.

| Member | Registry C | Prior-masked C | Stress C | Pseudo-trial C | Wins vs anchor |
|---|---:|---:|---:|---:|---:|
| Anchor: XGBoost depth-2, P28 (Submission 2 config) | 0.6219 | 0.6164 | 0.6277 | 0.6244 | — |
| XGBoost depth-2, P28D | 0.6351 | 0.5949 | 0.6459 | 0.6407 | 12/15 |
| XGBoost stumps, P28D | 0.6331 | 0.5979 | 0.6458 | 0.6400 | 12/15 |
| Balanced pair logistic, P28D | 0.6402 | 0.6223 | 0.6498 | 0.6428 | 13/15 |
| ETMart martingale trees, P28D | 0.6253 | 0.6061 | 0.6410 | 0.6304 | 9/15 |
| ByDay horizon classifiers, P28D | 0.6298 | 0.5965 | 0.6330 | 0.6359 | 11/15 |
| Equal-weight blend, 5 members | 0.6412 | 0.6111 | — | — | 14/15 |
| Equal-weight blend, 4 members | 0.6414 | 0.6138 | — | — | 13/15 |

Domain features added +0.0133 paired over the anchor (12/15 folds), above the documented +0.0060. The documented stumps advantage over depth-2 did not replicate on these settings (−0.002, 6/15). QoL composites were neutral (−0.001, 6/15) and the arm was dropped. Prespecified gates: disagreement passed (mean Spearman vs anchor 0.790–0.825), the blend beat the anchor on plain C, but the blend failed the prior-masked gate (0.6111 vs 0.6164) because domain-panel tree members lose 0.033–0.040 masked while the pair logistic loses 0.018 and beats the anchor masked.

Limitations: reused registry patients; member and feature choices informed by the community memo; masking is a sensitivity test and cannot establish trial performance. Stress and pseudo-trial scores imitate the trial cohort without measuring it.

## Phase 17 — Candidate evaluation and prespecified decision

Notebook reference — `17_candidate_eval.ipynb` (local working notebook).

**Question** — Which single candidate justifies Submission 3 under a decision rule fixed before running?

Three candidates (pair logistic alone; equal-weight pair-logistic + ETMart blend; the Phase 16 four-member blend) were evaluated against the Submission 2 anchor on fresh seeds 101, 271 and 919 with the Phase 16 harness. Rule: a candidate passes when its mean plain C and mean prior-masked C both reach the anchor's; among passers the highest mean plain C is selected; otherwise the slot is held.

| Member | Registry C | Prior-masked C | Stress C | Pseudo-trial C | Rule |
|---|---:|---:|---:|---:|---|
| Anchor (XGBoost depth-2, P28) | 0.6288 | 0.6183 | 0.6322 | 0.6311 | — |
| Pair logistic, P28D | 0.6428 | 0.6216 | 0.6511 | 0.6457 | passes — selected |
| Blend pair logistic + ETMart | 0.6427 | 0.6210 | — | — | passes |
| Blend four members | 0.6429 | 0.6127 | — | — | fails masking |

The pair logistic replicated from Phase 16 (0.6402 to 0.6428) with the lowest seed variance of any member (0.0017) and beat the anchor on all four axes. The four-member blend failed the masking gate again, replicating the Phase 16 mechanism: domain-panel tree members depend heavily on prior-treatment columns. The plain-C margin between the pair logistic and blend_pe (0.0001) is within noise; the prespecified tie-break selected the pair logistic, which is also the simpler deterministic artifact. The rule, candidate list and outcome are saved to `decision.json`.

Limitations: reused registry patients; candidates informed by Phase 16; masking, stress and pseudo-trial scores are local proxies and cannot establish trial performance.

## Submission 3 — balanced pair logistic

**Decision** — the prespecified Phase 17 rule selected the pair logistic alone (P28D panel, balanced l2 0.30) over both blends and the anchor.

Notebook reference — `18_submission_03_pairlogit.ipynb` (local working copy; committed run on Kaggle).

Local validation supported the candidate: mean registry C 0.6428 on fresh seeds 101, 271 and 919, beating the anchor on the plain (0.6428 vs 0.6288), prior-masked (0.6216 vs 0.6183), stress (0.6511 vs 0.6322) and pseudo-trial (0.6457 vs 0.6311) axes. The model is deterministic — no seeds, no sampling — and uses only numpy, scipy, scikit-learn and polars.

The offline Kaggle run completed and produced a validated `submission.csv`. The reported public score was **0.67 — the third consecutive identical public score**, despite local registry validation improving by roughly +0.03 C-index from the Submission 1 model family to this candidate.

Interpretation: the public board is a two-decimal aggregate over a 35% stratified subset in which trial patients carry half the weight. Registry-only gains of the size achieved here did not visibly move it. The trial stratum cannot be measured locally; the masked, stress and pseudo-trial axes are proxies only. The result is recorded as-is: three model families, one public score.

## Probe — score decomposition (30 December 2026)

The registry-reversed probe of the deterministic Submission 3 model printed 0.53 on the public leaderboard. Negating the registry predictions maps registry C to 1 - C exactly and leaves the trial half unchanged, so with Submission 3's 0.67:

- registry C = 0.67 - 0.53 + 0.5 = 0.64 (±0.01, two-decimal board)
- trial C = 0.67 + 0.53 - 0.5 = 0.70 (±0.01)

Findings: the local registry harness estimated the hidden-test registry half within 0.01 (0.6428 local); the trial stratum carries the larger gap to the published 0.71-0.73 cluster; and the local stress and pseudo-trial proxies under-estimated the actual trial C (0.6511 / 0.6457 vs 0.70), consistent with trial patients being easier to rank than the proxies suggested. The probe consumed one of the day's three submission slots; the kept board entry is the normal Submission 3 version.

## Phase 18 — Trial-transfer validation

Notebook reference — `18_trial_transfer.ipynb` (local working notebook).

**Question** — Do a schedule-invariant panel variant, SurvivalPFN membership, or equal-weight blends containing them beat the prespecified gates against the pair-logistic anchor?

Fresh seeds 11, 211 and 311; 75 fold/member scores; gates fixed before running (plain and masked at or above the anchor; complete-records C within 0.005; a blend preferred over the best single member only with mean Spearman at most 0.88 and plain C at least the single member's). The SurvivalPFN checkpoint was SHA-256 verified before any fit.

| Member | Registry C | Prior-masked C | cr C | Pseudo-trial C | Wins vs anchor |
|---|---:|---:|---:|---:|---:|
| Anchor: pair logistic, P28D | 0.6463 | 0.6274 | 0.6557 | 0.6493 | — |
| Pair logistic, P28DS (ECOG max removed) | 0.6447 | 0.6262 | 0.6530 | 0.6481 | 2/15 |
| Blend pairlogit + PFN | 0.6375 | 0.6102 | 0.6445 | 0.6407 | 3/15 |
| Blend pairlogit + P28DS + PFN | 0.6424 | 0.6203 | 0.6498 | 0.6458 | 4/15 |
| SurvivalPFN, P28D | 0.6090 | 0.5705 | 0.6122 | 0.6126 | 0/15 |

No candidate passed; the slot is held and the decision is recorded in `decision.json`. SurvivalPFN was the weakest member tested in any phase despite genuine disagreement (Spearman 0.71-0.72 with the pair logistic); removing the ECOG maximum cost almost nothing on registry (−0.0017), which makes the schedule-invariant panel cheap insurance if a future trial-facing judgment ever needs it, though no local evidence supports a trial benefit. Measurement correction applied: the Phase 16-17 `stress_c` axis is relabeled `cr_c`; the visit-inflation shift was inert for panels excluding n_days and TOTALS columns.

Limitations: reused registry patients; SurvivalPFN received median-imputed raw values without one-hot or scaling, and its published trial usage cannot be replicated here; trial performance remains unmeasured.

## Phase 19 — Kernel pairwise replication (independent-model experiment)

Notebook reference — `19_kernel_pairwise.ipynb` (local working notebook; experiment run under the independent model's mission).

**Question** — Does a faithfully scoped kernel/Nyström pairwise ranker beat the pair-logistic anchor on P28D under prespecified gates?

Fresh seeds 19, 1907 and 2607; 30 paired fits (anchor + kernel per fold); gates frozen before fitting: mean paired plain gain at least +0.003, positive in at least 2 of 3 seed families, masked-prior delta at least −0.002, cr delta at least −0.005. A numerical gradient check passed before fitting (max error 8.3e-11). The first run failed on a masking assignment (pandas 3 dtype strictness; error-log E5 extension); the fix touched no prespecified setting.

| Member | Registry C | Prior-masked C | cr C | Pseudo-trial C |
|---|---:|---:|---:|---:|
| Anchor: pair logistic, P28D | 0.6443 | 0.6260 | 0.6539 | 0.6472 |
| Kernel: Nystroem-RBF + pair logistic, P28D | 0.6121 | 0.6007 | 0.6128 | 0.6131 |

The kernel lost on every axis: mean paired gain −0.0321, 0/3 seed families positive, component Spearman 0.709. All four gates failed and the blend was not evaluated. Decision: hold, saved to `decision.json`.

The community's documented +0.0109 kernel gain was kernel over ridge Cox; the anchor here is already a pairwise model, so the replication tested a contrast the project had passed. Limitations: reused registry patients; Nystroem hyperparameters fixed at published defaults without tuning (per prespecification); trial effects unmeasurable.

## Phase 20 — Compact clinical recipe replication

**Question** — Does the reported compact clinical Cox/XGBoost v3 recipe beat the Phase 17 pair-logistic P28D anchor on matched fresh registry folds and prespecified sensitivity views?

The local notebook independently implements the published v3 variant B feature construction described in [ajuarez93's report](https://www.ajuarez93.com/competitions/novartis-breast-cancer) and [public notebook](https://github.com/ajuarez93/kaggle/blob/main/novartis-breastcancer/v3-compact-clinical-cox.ipynb). The reported public score is participant-reported and not a guarantee. The project's stored compact panel is not the same feature set; this phase explicitly rebuilds and checks the reported 123-column variant B before fitting. `STAGEINITDAY` is named stage-init timing, not treated as a confirmed diagnosis date.

Candidate settings frozen before fitting: Breslow Cox L2=5; XGBoost `survival:cox`, depth 2, learning rate 0.02, 226 rounds and three fixed model seeds; blend 0.1 Cox / 0.9 XGBoost percentile ranks. Re-estimate the Phase 17 `LinePairs(l2=0.30, balance=True)` P28D anchor within the same folds. Compare on event-by-follow-up-quartile five-fold splits with fresh seeds 1601, 1602 and 1603. Report plain C, validation-only prior masking, and the fixed ECOG <= 1-or-missing / THERAPY2 == 1 / censor-at-day-1155 registry slice. The latter is a proxy and cannot measure trial C.

Prespecified gate: mean paired plain-C gain >= +0.003; positive plain gain in at least two of three split-seed families; mean prior-masked and trial-like-slice gains each >= -0.002. Any undefined required slice score means hold. The gate was not changed after results.

The user-run notebook completed all 7 code cells without errors. The feature-panel assertion and numerical gradient check passed; all 30 paired fold/model scores were finite. Artifact audit confirmed three matching seed summaries and three OOF files with 1,146 unique IDs and finite predictions.

| Paired candidate-minus-anchor view | Mean gain | Positive seed families |
|---|---:|---:|
| Plain registry C | −0.019921 | 0/3 |
| Prior-masked registry C | −0.025691 | — |
| Trial-like registry proxy C | −0.020487 | — |

**Decision** — `hold_no_candidate_passed`; every gate failed. The candidate was not submitted, and no public score was measured. The trial-like slice is a registry proxy, not trial validation; the trial half remains unmeasured.

## Phase 21 — Alias-harmonized burden-feature ablation

**Question** — Do compact family-level summaries of sparse SOC/ATC fields and an all-therapy count improve the P28D pair-logistic anchor on matched registry folds?

An exact-competition public repository proposes folding sparse adverse-event and concomitant-medication codes into broader burden totals and counts. Its [README](https://github.com/coursegit24/kaggle-novartis-breast-cancer) reports public 0.69, but its saved [`final_results.json`](https://github.com/coursegit24/kaggle-novartis-breast-cancer/blob/main/results/final_results.json) contains local metrics only (ensemble mean 0.6411) and no verifiable Kaggle submission reference; the repository has no license file. This is a feature hypothesis only; no code was copied.

An aggregate-only audit of this project's raw patient table found 263 sparse-code fields across the SOC/HLG/ATC families, of which 59 were zero throughout the 1,146-row registry training table. Three such fields were nonzero in the six-row test placeholder, all on `STUDYTYPE=1` placeholder rows. `THERAPY5` was also zero in training and nonzero in the placeholder. This verifies a schema/alias pattern only; the six-row placeholder does not reveal hidden-test prevalence or outcomes.

The Phase 17 anchor is P28D (116 predictors). The candidate keeps it intact and adds the four supplied totals `SAECOUNT`, `CTCCOUNT`, `MHCOUNT`, `CMCOUNT`, plus nine deterministic features: sum and nonzero-code count for each of `SAESOC_*`, `CTCSOC_*`, `MHSOC_*`, `CMATC_*`, and sum of `THERAPY1..5`. Raw sparse code columns are not model inputs. Blank breakdown entries are zero-filled only within the family summaries; supplied totals remain separate because some positive totals have blank breakdowns. Candidate width: 129 predictors.

Both anchor and candidate use `LinePairs(l2=0.30, balance=True)`, refit on matched five-fold event-by-follow-up-quartile splits with fresh seeds 5301, 5302 and 5303. Report plain registry C, the existing prior-masked sensitivity, and the fixed ECOG/regimen/censor-at-day-1155 trial-like registry proxy. The proxy is not trial validation. Prespecified gate: mean paired plain gain >= +0.003; positive plain gain in >=2/3 seed families; mean masked and trial-like gains each >= -0.002; any undefined required score means hold. Artifacts: `experiments/phase21_alias_burden/` (local, ignored). The user runs the notebook; no fits have been run by the assistant.

### Phase 21 review

The user-run notebook completed all 6 code cells without errors. The first Section 3 attempt failed because `anchor_frame` retained `SAECOUNT`, `CTCCOUNT`, `MHCOUNT`, and `CMCOUNT` even though those columns were absent from the selected 116-column `anchor_columns` list; joining the separate totals therefore duplicated names. The fix constructs the candidate from `anchor_frame[anchor_columns]` before adding totals and aggregates. The full rerun completed.

The 30 fold/model scores are finite (15 per model); all three seed summaries match the fold scores, and each of the three OOF files contains 1,146 unique IDs and finite risks. Mean paired gains:

| View | Mean gain | Gate |
|---|---:|---|
| Plain registry C | −0.001275 | Fail; required >= +0.003 and 2/3 positive seed families, observed 1/3 |
| Prior-masked registry C | −0.002377 | Fail; required >= −0.002 |
| Trial-like registry proxy C | −0.003359 | Fail; required >= −0.002 |

**Decision** — `hold_no_candidate_passed`. The feature candidate was not submitted; no public score was measured. This phase provides no evidence about actual trial C.

## Phase 22 — Interval-hazard rank blend

**Question** — Does a pooled person-period interval-hazard model add complementary registry ranking signal to the P28D pair-logistic anchor?

The community evidence lists IntervalHazard (person-period expansion) as a low-weight member of a public recipe, but the project has no implementation or reported result for this learner. An aggregate-only follow-up audit found a maximum of 2,416 post-landmark days; 103/1,146 patients had follow-up at or beyond day 1,800 and four events occurred later. Phase 22 therefore fixes the horizon at 1,800 days rather than extrapolating a hazard model beyond observed support. It tests one candidate: a 50/50 blend of within-fold percentile ranks from the re-estimated P28D `LinePairs(l2=0.30, balance=True)` anchor and a pooled `HistGradientBoostingClassifier` hazard learner. The hazard uses fixed 90-day intervals through 1,800 post-landmark days and fixed ByDay base parameters (`max_iter=125`, `max_leaf_nodes=5`, `learning_rate=0.045`, `l2_regularization=6`, `min_samples_leaf=20`). Censored patients contribute only fully observed intervals; events contribute their event interval. Risk is negative restricted mean survival time through the fixed horizon.

Evaluate on matched five-fold event-by-follow-up-quartile splits with fresh seeds 6201, 6202 and 6203, training-fold preprocessing, prior-masked sensitivity, and the fixed ECOG/regimen/censor-at-day-1155 trial-like registry proxy. The proxy is not trial validation. Frozen gate: mean paired plain gain >= +0.003; positive plain gain in at least 2/3 seed families; mean prior-masked and trial-like-proxy gains each >= -0.002; any undefined required score means hold. No public-score tuning. The user runs the notebook; no fits have been run by the assistant. Artifacts: `experiments/phase22_interval_hazard/` (local, ignored). A pass would justify review of an offline candidate, not a score claim or trial-performance claim.

### Phase 22 review

The user-run notebook completed all 6 code cells without errors. The artifact audit found 45 finite fold-score rows (15 per model), three seed summaries matching the fold results, and three OOF files with 1,146 unique IDs and finite predictions. Recomputed gains match `decision.json`.

| View | Mean paired gain | Frozen gate |
|---|---:|---|
| Plain registry C | +0.001052 | Fail; required >= +0.003 (positive in 2/3 seed families) |
| Prior-masked registry C | −0.008250 | Fail; required >= −0.002 |
| Trial-like registry proxy C | −0.002708 | Fail; required >= −0.002 |

The component means on plain registry C were 0.643517 for the re-estimated pair-logistic anchor, 0.633710 for interval hazard, and 0.644569 for the 50/50 blend. **Decision: `hold_no_candidate_passed`**; three of the four frozen criteria failed. The proxy remains a registry sensitivity analysis, not trial validation.

At the user's explicit direction, the offline Kaggle notebook was used for Submission 4 despite the gate failure. The user reports that it scored **0.68**, improving on the previous reported best of 0.67. The provided `output.json` snapshot was empty, so the Kaggle execution/version and score were not independently audited in this review; preserve the score as user-reported. This public result does not change the local decision or show whether the trial component improved.

The user reports that Kaggle permits up to three submissions per day and uses the best two for final scoring. This supersedes the project's earlier self-imposed three-slot lifetime policy. Daily slots are optional capacity for distinct candidates; do not fit blend weights to public-board outcomes.

## Phase 23 preparation — censored-time AFT complementarity

**Question** — Does a tree-based accelerated-failure-time objective add a distinct ranking signal to the current pair-logistic/interval-hazard submission?

XGBoost `survival:cox` was tested in Phase 14, but XGBoost `survival:aft` has not been tested in the local phase record. The [official AFT guide](https://xgboost.readthedocs.io/en/stable/tutorials/aft_survival_analysis.html) represents event and right-censored labels as lower/upper time bounds, with an infinite upper bound for right censoring. The current Phase 22 blend is the local comparator and Submission 4 is the user-reported public best (0.68).

Freeze the candidates before fitting: AFT alone, and a 50/50 within-fold percentile-rank blend of AFT with a freshly re-estimated Phase 22 pair-logistic/interval-hazard blend. Use the 116-feature P28D panel, matched five-fold event-by-follow-up-quartile folds, and fresh seeds 7301, 7302 and 7303. Convert `PROGRESSDAY` to time after Day 99; event labels are `[duration, duration]`, censored labels `[duration, +inf)`. Reuse Phase 14 shallow-tree settings (`max_depth=2`, `eta=0.03`, `min_child_weight=10`, `lambda=5`, `max_bin=64`, `nthread=4`, 250 rounds), with `objective=survival:aft`, normal loss and scale 1.2. Risk is negative predicted survival time. All preprocessing is fitted within each training fold.

Frozen gate for either candidate: mean paired plain-C gain >= +0.002 over the re-estimated incumbent blend; positive plain gain in at least two of three seed families; mean prior-masked and trial-like-proxy gains each >= -0.002; any undefined required score means hold. Report paired OOF rank correlation as a complementarity diagnostic, not as a selection target. If locally supported, prepare AFT-alone and AFT-plus-incumbent notebooks as distinct candidates. The user-reported three-per-day allowance and best-two final selection permit exploration, but do not justify leaderboard tuning or a claim of trial transfer. `notebooks/23_aft_complementarity.ipynb` and the fixed `XGAFT` ranker were prepared and run; results are recorded below, and no Kaggle candidate was prepared.

### Phase 23 review

The user-run notebook completed all 6 code cells with no error outputs and execution counts 1–6. The saved artifact audit found 45 fold-score rows (15 per seed), 6 seed/candidate summary rows, and three 1,146-row OOF rank files with finite predictions. Recomputed values match `decision.json`.

| Candidate | Mean plain gain | Positive seed families | Mean masked gain | Mean trial-like gain | Result |
|---|---:|---:|---:|---:|---|
| AFT alone | -0.003804 | 0/3 | -0.008131 | +0.001005 | Hold |
| 50/50 AFT/incumbent blend | +0.001221 | 3/3 | -0.001076 | +0.003037 | Hold |

The AFT-alone candidate failed plain, seed-family, and masked gates. The blended candidate exceeded the masked/proxy thresholds and was positive in all seed families, but remained below the frozen +0.002 mean plain-gain threshold. Both saved decisions are `hold_no_candidate_passed`. At the user's later explicit direction, `kaggle/23_submission_05_aft_blend.ipynb` was prepared as an exploratory override, using the same fixed weights as the evaluated Phase 23 blend. Its later user-reported Kaggle result is recorded in the Submission 5 review below. This does not change the local gate or establish trial performance.

## Phase 24 preparation — within-landmark clinical trends

**Question** — Do robust, elapsed-time-normalized slopes for repeated ECOG and vital-sign measurements add registry ranking beyond P28D?

Freeze one candidate before fitting: P28D pair logistic with slope features from measurements on at least three distinct observed days between day 0 and the 99-day landmark. Collapse ECOG same-day readings to the worst grade and vital-sign same-day readings to the median. Report slopes in units per 100 elapsed days using Theil-Sen regression. Exclude visit counts, schedules, questionnaires, and public-score outcomes.

Use fresh seeds 7401, 7402 and 7403 with matched event-by-follow-up-quartile five-fold splits. Re-estimate P28D on each identical fold. Frozen gate: mean paired plain gain >= +0.003, positive gain in at least two of three seed families, mean prior-masked gain >= -0.002, mean fixed trial-like registry-proxy gain >= -0.002, and finite required scores. A pass justifies preparing a distinct offline Kaggle notebook; it does not establish trial performance or guarantee a public score above 0.68.

### Phase 24 review

The user-run notebook completed all 6 code cells with execution counts 1–6 and no error outputs. The Section 5 preprocessing-dimension error was fixed by applying separate fold-fitted transforms to the P28D anchor and augmented trend panel. Audit found 30 finite fold-score rows (10 per seed), three summary rows, and three OOF files with 1,146 finite predictions each; recomputed summary values match the saved `decision.json`.

| View | Mean paired gain | Frozen gate |
|---|---:|---|
| Plain registry C | +0.000605 | Fail; required >= +0.003 |
| Prior-masked registry C | +0.000442 | Pass; required >= -0.002 |
| Trial-like registry proxy C | +0.000556 | Pass; required >= -0.002 |
| Positive plain seed families | 2/3 | Pass; required >= 2/3 |

Decision: `hold_no_candidate_passed`; the candidate failed only the required mean plain gain. No Kaggle candidate from Phase 24 was prepared. This result is registry-only; the proxy does not measure trial performance and no public score was obtained.

## Submission 5 preparation — AFT blend (exploratory override)

At the user's explicit direction, prepared `kaggle/23_submission_05_aft_blend.ipynb`. It combines within-`STUDYTYPE` percentile ranks with fixed weights: 0.50 AFT, 0.25 P28D pair logistic, and 0.25 interval hazard. These are exactly the Phase 23 fixed 50/50 AFT/incumbent weights; no public-score-based tuning or new local fitting was performed. The Phase 23 blend missed its frozen mean plain-C gate (+0.001221 vs +0.002), so this preparation is explicitly an exploratory override, not a gate pass.

### Submission 5 review

The user reports running and submitting the notebook and receiving a public score of **0.68**, tying Submission 4 and not improving the displayed score. The attached `output.json` snapshot was empty, so the score and Kaggle version are not independently audited here. The local Phase 23 gate remains unchanged; this public result does not establish trial performance or show which stratum contributed to the score.
