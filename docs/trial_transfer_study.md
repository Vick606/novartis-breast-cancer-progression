# Trial-transfer study — 30 December 2026

**Purpose.** Identify evidenced mechanisms to lift the trial-stratum C (probe-measured 0.70 ± 0.01) toward the published saturation level (~0.76), which moves the aggregate 0.67 → ~0.70–0.72. The registry stratum is 0.64 ± 0.01 and the local harness is calibrated to it within 0.01 (Phase 17 OOF 0.6428 vs hidden-test 0.64).

## 1. Decisive finding: the public leaderboard top is a measurement artifact

leoprovorov's "Day 100 Risk Set" notebook (public LB **0.80**) documents a **leaderboard-inversion** method (attributed to ukiyo, "LB 0.80 by reading the leaderboard", dataset `nbc-rebuilt-public-recipes`, Apache 2.0):

- About 285 public notebooks print scores over the *same* hidden test patients; each printed score is one measurement of hidden outcomes (304 readings collected; some authors submitted constants for one half, which is subtracted).
- The authors rebuild all public recipes from their published code, recompute their rankings on the hidden test patients, and run an exact Gibbs sampler over per-patient progression/dropout states and board membership, constrained by every printed score.
- Patients are then re-ordered to maximize expected public-board concordance ("ps_order"). The notebook states the 0.80 gain "belongs to the public-board patients, not to a better medical model"; the same notebook's honest model rankings score **0.73–0.74**, and the author expects the private board to score "clearly lower".
- Simulated boards of the real size: plain linear inversion reached 0.808, the exact sampler 0.819.

**Implications.**

1. The reported top (~0.80–0.84) is consistent with this technique, not with legitimate modeling. Given published trial ceilings (~0.76–0.78) and registry ceilings (~0.65–0.68), a legitimate aggregate above ~0.74 is arithmetically out of reach.
2. Do not chase the public top. Its gains are public-subset-specific; the private board (65% of the final ranking) punishes them. The notebook's own advice: "A high public score alone says little here... Choose the two final submissions by hand."
3. The legitimate frontier to target is **0.71–0.73 aggregate** (prvsiyan 0.72 V7; siemmebrahtu 0.72; kalidenaiarys 0.71–0.72; rebuilt public readings cluster 0.65–0.71).
4. **Integrity boundary for this portfolio:** we do not rebuild others' recipes to infer hidden labels. Our discipline — prespecified rules, local gates, no fitting to leaderboard history — is both principled and, per the technique's own authors, the correct strategy for the private board.

## 2. Where the aggregate target lives

Score = (C_reg + C_trial) / 2. Our probe: 0.64 / 0.70 → 0.67. Aggregate **0.70 requires trial ≈ 0.76** at the current registry half (or 0.66 registry + 0.74 trial). Published cluster quotes: trial C 0.74–0.78, registry C 0.66–0.68. prvsiyan's 15-probe linear-program analysis: the trial half saturates near 0.76–0.78 for every public recipe ("no recipe ranks the trial patients clearly better than version 1 did on the first day"), and the 0.70 → 0.71 step came from the registry half. Trial 0.76 is therefore reachable but saturated — it requires the cluster's mechanisms, not a single better model.

## 3. Documented trial-side mechanisms, evidence-ranked

### 3.1 SurvivalPFN as a trial-facing member

- SurvivalPFN v0.1 (Qi, Balazadeh et al., Apache 2.0; paper: *Amortizing Survival Prediction via In-Context Bayesian Inference*): a prior-data fitted transformer trained on synthetic right-censored survival DGPs. Inference is a single forward pass over (context X, times, events) + query covariates — no fine-tuning, censoring-native, CPU in seconds, no parametric assumptions.
- AlekseiProvorov's Day-100 recipe (0.72; earlier notebook version, credited through prvsiyan's re-implementation) uses SurvivalPFN **for trial patients**: in prvsiyan's code the trial branch weighs it 0.35 inside the day-100 member (`day100_trial = .65·(.65·wide + .35·cox) + .35·rank01(pfn)`), fitted on a landmark table.
- Offline Kaggle availability (verified this study): `leoprovorov/survivalpfn-v01-offline` (75.6 MB; official checkpoint + pinned inference code; SHA-256 `a7b84480…` matches prvsiyan's verification) and `sid0sid/novartis-offline-kit` (515 MB; wheels + TabPFN v2/v2.5 + TabICL v2 + SurvivalPFN, CC0). Kaggle images include torch.
- Local dependency cost: torch (CPU) + `survivalpfn` + checkpoint — a one-time install would let us validate the member on registry folds (plain/masked/stress/pseudo-trial) exactly like every other member, before any trial judgment.
- Rationale for trial transfer (not local proof): the amortized in-context estimator has no registry-specific fitted structure to overfit; disagreement with linear/tree members is expected — and siemmebrahtu's 0.72 came precisely from adding a disagreeing member (ρ ≈ 0.81 vs ≥ 0.90 for the rest, +0.005, 12/15 folds).

### 3.2 Within-STUDYTYPE rank blending and per-study assembly

- The metric ranks within each stratum, so blends should combine ranks computed **within STUDYTYPE** (prvsiyan: "The final prediction is ranked within each STUDYTYPE of the test set, which matches the structure of the metric"; independent forks combine "within each STUDYTYPE group separately").
- prvsiyan's `predict()` branches by study type for two members (different components and weights for trial vs registry).
- Our Phases 15–17 blends ranked within validation folds — all-registry locally, so the mechanism is validated; the Kaggle notebook needs explicit within-study rank code for the hidden test.

### 3.3 Schedule-invariant feature menus

- prvsiyan's "TRIAL" menu = patient + prior + slim visit values **without maxima**: "more visits give larger maxima" — max statistics are visit-count-dependent, and trial protocols fix denser visit schedules.
- Our P28D includes `ECOG_ECOG_max` (schedule-dependent); VS medians/firsts are less dependent; domain recency and counts are protocol-tolerant by construction.
- A local proxy exists: our **stress axis** inflates visit counts to the training 90th percentile. Schedule-dependent features should degrade under stress; schedule-invariant ones should not. A max-vs-last/baseline ECOG ablation under stress is measurable now, on matched folds.

### 3.4 Diverse equal-weight blending

- Documented twice: siemmebrahtu's 0.72 (one disagreeing member), and prvsiyan/caoyupeng's fold test (equal shares beat board-searched weights in 5/5 folds).
- Our blend_pe (pairlogit + ETMart) tied pairlogit alone in Phase 17 (plain +0.0001, masked −0.0006): blending helps only when members genuinely disagree. SurvivalPFN is the most promising disagreement source available to us offline.

## 4. Documented dead ends (do not revisit)

Deeper trees and CatBoost with Cox loss on registry folds; greedy member selection from candidate pools; visit-count/schedule features ("they follow the protocol or the clinic, not the disease"); TabPFN on wide tables; weights fitted to public-score history; **leaderboard inversion** (integrity boundary — §1).

## 5. Registry-side headroom (deprioritized)

We are at 0.64 against published 0.66–0.68: ~0.02–0.04 remaining, worth ~0.01–0.02 aggregate. Community ablations show slope/trend additions ≈ 0 or negative ("visit counts and timing: −0.006"; "ECOG slope +0.0006"); the best local configuration ever seen here (Block K, 0.6519) did not carry to the board. No high-confidence registry lever identified; skip unless a free win appears in Phase 18 ablations.

## 6. Proposed Phase 18 (prespecified, gated)

1. **Environment decision (user):** install torch-CPU + `survivalpfn` + the Apache-2.0 checkpoint locally (~0.5–1 GB one-time) so the SurvivalPFN member can be validated on registry folds like every other member — recommended — or proceed Kaggle-side only (weaker evidence, heavier submission risk).
2. **Phase 18 notebook (local, measurable):**
   - Schedule-invariance ablation: ECOG max vs last/baseline variant under plain and stress axes, matched folds, fresh seeds.
   - SurvivalPFN member on matched folds (plain/masked/stress/pseudo-trial + Spearman vs pairlogit), if step 1 installs cleanly.
   - Within-study equal-weight blend candidates {pairlogit, schedule-invariant member, pfn?} vs the pairlogit-alone anchor.
   - **Gates (fixed before running):** anchor = pairlogit_p28d re-estimated on Phase 18 folds; a candidate passes when plain ≥ anchor, masked ≥ anchor, and stress ≥ anchor − 0.005; a blend is preferred over the single member only if it passes all axes with ≥ 1 member at ρ ≤ 0.88.
3. **Submission 4 (Kaggle):** the winning configuration + within-STUDYTYPE rank code + the SurvivalPFN offline dataset attachment (if selected); offline Save & Run All; gated by Phase 18; the 0.67 floor stays protected by re-submission.
4. **Expectations, stated plainly:** the realistic legitimate target is aggregate **0.70–0.72** (trial 0.73–0.76). The trial stratum cannot be validated locally; SurvivalPFN-for-trial and within-study ranking are published-rationale judgments, documented as such. The public board is a 35% subset, two decimals, currently topped by inversion artifacts — we read it as a weak signal, never as a target.
