# Community evidence and the Rank-1 recipe

Research memo, 29 December 2026. Sources read directly: prvsiyan "Breasts and Hope." (public 0.72, best V7, Apache 2.0, read in full), siemmebrahtu "add a model that disagrees" (LB 0.72), ajuarez93 competition write-up (0.69-0.70), kalidenaiarys / caoyupeng / starter-kit references cited therein. Leaderboard values are self-reported by those authors and were not independently verified here.

## 1. The leaderboard is decomposable, and the halves are bounded

prvsiyan's probe trick: submit a second file with the registry rows' prediction order reversed. Registry C becomes 1-C, the trial half is unchanged, so:

- registry = printed - reversed + 0.5
- trial = printed + reversed - 0.5

It costs one submission per day's allowance and deliberately scores badly; it is never selected as final.

Their own last version: printed 0.71 = **registry 0.66, trial 0.76**. Their linear-program analysis of 15 probed submissions (17-21 December) concluded:

- The trial half is saturated near 0.76-0.78 across every public recipe. "No recipe ranks the trial patients clearly better than version 1 did on the first day."
- The step from 0.70 to 0.71 "most likely came from the registry half."
- Board state on 21 December: 914 of 2,681 teams at 0.71; 9 at 0.72. Equal printed scores order by full precision, then time.

**Consequence for our target.** The metric is (C_reg + C_trial)/2. A score of 0.84 would require both strata >= 0.68 and, given the published trial ceiling (~0.76-0.78), a registry C of ~0.90+, which no public recipe approaches (registry fold C tops out near 0.65-0.68). The reported leader at 0.84 is inconsistent with all available evidence and must be re-verified. The realistic published ceiling is 0.72-0.73; our 0.67 leaves roughly +0.03-0.05 of evidenced headroom.

**Our own decomposition (30 December 2026).** The registry-reversed probe of the Submission 3 pair logistic printed 0.53 against the normal 0.67, giving registry C 0.64 and trial C 0.70 (each ±0.01 on the two-decimal board). The trial stratum carries the larger gap to the published 0.71-0.73 cluster. The local registry harness (0.6428 mean OOF) matched the hidden-test registry half within 0.01 — direct evidence that repeated registry CV estimates the registry stratum honestly, and that the local stress and pseudo-trial proxies were conservative against the actual trial C.

## 2. The Rank-1 recipe (caoyupeng's blend, as re-implemented by prvsiyan)

Seven public rankers, fitted on folds and on everybody, converted to normal scores, mixed with per-study shares:

| Member | Registry share | Trial share |
|---|---:|---:|
| kalidenaiarys wide panel (bagged boosted Cox + clinical booster) | 0.39 | 0.42 |
| Roman M clinical Cox trio | 0.20 | 0.21 |
| AlekseiProvorov Day 100 (trial: SurvivalPFN) | 0.19 | 0.21 |
| caoyupeng probit ensemble (155 clinical columns, 6 rankers, 50 folds) | 0.10 | 0.08 |
| caoyupeng interval hazard | 0.05 | 0.04 |
| Malyshev Danil domain pair | 0.03 | 0.02 |
| goodpjw2008 compact models | 0.04 | 0.00 |
| caoyupeng wide clinical models | 0.00 | 0.02 |

Critical fold test: the shares are "exact parabola peak weights" searched on the public board. **On five registry folds, equal shares beat those weights in every fold (0.645 vs 0.635; trial shares 0.643 vs 0.634).** The authors submitted the board-scored weights anyway and flagged the tension in Limits. siemmebrahtu independently found equal weights beat 1,500 optimized weightings locally, and the LB fell 0.72 -> 0.71 when weights were optimized.

siemmebrahtu's separate gain: adding one member that *disagrees* (rank correlation ~0.81 vs >= 0.90 for the rest) beat the mix alone in 12 of 15 held-out folds (+0.005).

## 3. Documented feature ideas (caoyupeng, Apache 2.0)

From the masked site codes, with semantics consistent across studies:

- **Liver = METALOC4.** Visceral sites = METALOC1/3/4/5. Bone = METALOC2 (bone-only = METALOC2 and exactly one site).
- **Faded recency** for prior therapy: 1/(1+days/tau), 0 when none. tau = 365 and 1095 for medication start/end and diagnosis date; tau = 730 for radiotherapy end and surgery. log1p transforms of start/end days also kept.
- **Liver products**: liver x {recurrent disease, ECOG+0.5, grade, receptor-negative, young (age group <= 2), recency start-365, multi-metastatic (>= 2 sites)}.
- **Biology composites**: grade>=3 x receptor-negative, young x premenopausal, fulvestrant x prior medication, endocrine resistance (progression-induced discontinuation or regimen ended <= 365 days ago), early relapse (recurrent and < 1825 days since diagnosis), log time since diagnosis.
- **QoL composites**: function (SCORE1/2/5 means), symptoms (SCORE3/4 means), reserve (function - symptoms at first), plus pulse pressure, shock index, weight change percentage, mean heart rate.
- Adverse-event totals (SAE/CTCAE/history/medication counts) enter as counts; visit counts are never given to a model.

Documented fold gains: domain features over ridge Cox 0.6339 -> 0.6398 (+0.0060, better in 87% of folds). Caution from the authors' own Limits: these features were designed with the training set in view and the folds used for many comparisons; expect less on new patients.

## 4. Documented model gains and failures

Worked (registry folds, paired):

- **Stumps instead of depth-2 trees**: 0.6209 -> 0.6272 (+0.0063, 87% of folds). "Tree interactions do not pay here."
- **Kernel/pairwise instead of linear**: 0.6398 -> 0.6507 (+0.0109, 93% of folds). Pairwise logistic over comparable pairs is a smooth stand-in for Harrell's C; risk sets as cumulative sums make the fit cheap (424,721 pairs built once, reused).
- Block K (five kernel rankers + CatBoost on 94 columns): local 0.6519, best local, but behind on the public board.

Did not work:

- Deeper trees; CatBoost with Cox loss on registry folds.
- Greedy member selection from sixty candidates (ahead on selection folds, behind on new ones).
- Visit counts: "they follow the protocol or the clinic, not the disease."
- TabPFN on the wide table (0.631) or random column subsets (0.638); compact tables 0.639-0.643.
- Additive score combinations across recipes.

Learner families available offline: ridge Cox (exact gradient, cumulative-sum risk sets), XGBoost Cox/AFT, ExtraTrees on martingale residuals, kernel/Nyström Cox and pairwise logistic, ByDay horizon classifiers ("progressed before day h", dropouts excluded), IntervalHazard (person-period expansion), SurvivalPFN v0.1 (Apache 2.0, understands censoring, CPU seconds, distributed as a public offline Kaggle dataset), TabPFN v2 with target transforms (martingale residual, event percentile, expected log time, four horizons).

## 5. Transfer-robust validation design (adopt for Phases 16-17)

- Folds stratified on **event x follow-up-time quartile** (layer = 4*event + digitize(time, [.25,.5,.75])), reshuffled per repeat, 5 folds x 5 repeats.
- Per fold, three scores: C on all validation patients; **stress** = C on complete-record patients after `trial_shift` (every patient given protocol-like visit counts at the training 90th percentile, plus Poisson-noise-inflated event/history/medication totals); **pseudo-trial** = C on patients who would pass typical entry rules (ECOG <= 1 or unrecorded, receptor-1 not positive, no chemotherapy in the advanced setting).
- The authors' caveat: the last two imitate the trial, they do not measure it.

## 6. Map onto our plan

- Phase 16 (ranker lab): our 28-predictor compact panel plus adapted domain features (recency transforms, liver products, biology composites using our STAGEINIT/STAGEBSL, RECSTATUS, HISTGRAD, AGEGROUP, ECOG, VS medians, PriorMED/PriorRAD/PriorSUR summaries). Rankers: XGB Cox stumps vs our depth-2 anchor, ETMart, balanced pairwise logistic, ByDay horizon classifiers, IntervalHazard. Event x time-quartile folds, repeated seeds. Report fold C, pairwise Spearman matrix, equal-weight blends.
- Phase 17: equal-weight rank blend, within-STUDYTYPE rank code for the hidden test, stress and pseudo-trial checks, prior-masking sensitivity.
- Submission 3: equal-weight blend of qualified members, within-study ranks, offline-safe libraries only. Equal weights, no board-searched shares.
- Deferred options: reversed-order probe to decompose our own 0.67 into halves (costs one submission; not needed to act now); SurvivalPFN via the public offline dataset (dependency complexity); a second blend slot.

## 7. Attribution

The blend structure, weights, feature ideas (faded recency, liver products), domain features and several recipes are from caoyupeng, kalidenaiarys, Roman M, AlekseiProvorov, Malyshev Danil, goodpjw2008 and prvsiyan, all public under Apache 2.0, as credited in "Breasts and Hope." SurvivalPFN v0.1 by Shi-ang Qi, Vahid Balazadeh and collaborators. TabPFN v2 (Hollmann et al., Nature 2025), Prior Labs License. Our code must keep Apache 2.0 notices when adapted.

## 8. Phase 16 replication notes (30 December 2026)

Local results from `notebooks/16_ranker_lab.ipynb` (see `docs/experiment_log.md`) testing the documented levers on our own folds:

- The pair enumeration reproduced the documented 424,721 comparable pairs exactly, and the pair-based C matched the competition scorer to 1e-9.
- The pairwise logistic was again the strongest single lever: 0.6402 registry C versus 0.6351 for depth-2 XGBoost on the same panel, and the only member to beat the anchor under prior masking (0.6223 vs 0.6164) and on both the stress and pseudo-trial checks.
- Domain features added +0.0133 paired over the 28-predictor anchor (12/15 folds), exceeding the documented +0.0060.
- The documented stumps-over-depth-2 gain did not replicate on our XGBoost settings and panel (−0.002, 6/15) — settings sensitivity, consistent with the memo's caution about fold reuse.
- Equal-weight blending matched the documentation on plain C: both blends exceeded every single member (0.6412/0.6414). But the five-member blend failed the prior-masked gate because domain-panel tree members depend heavily on prior-treatment columns (masked drops of 0.033–0.040 vs 0.018 for the pair logistic).
