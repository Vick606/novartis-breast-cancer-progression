# Independent review: why the score is stuck at 0.67

## 1. Your understanding of the project

This is an offline, CPU-only Kaggle ranking task evaluated by the mean of two equally weighted, study-specific Harrell C-indices. The 1,146 labeled patients are all registry patients; the hidden test includes both registry and trial patients. The project has built a careful feature and validation pipeline, compared multiple model families, and improved its registry-only cross-validation frontier to about 0.646. Three structurally different submissions all displayed 0.67 publicly. A reversed-registry-order probe estimates the latest submission's public-subset components at registry 0.64 and trial 0.70, with roughly 0.01 precision. Phase 18 then tested a schedule-invariant panel and SurvivalPFN-containing blends against prespecified local gates; none passed. The unresolved problem is not simply fitting a better registry model: trial labels are absent, and the observed trial component is the weaker half.

## 2. Verdict on your diagnosis: what you agree with, what you dispute, what you are missing

**Agree.** The trial side is the main evidenced shortfall in the probe decomposition, and no available local proxy is a substitute for trial labels. The Phase 18 hold is justified: P28DS lost 0.0017 registry C, SurvivalPFN lost substantially more, and its disagreement did not rescue either blend. The locally validated registry lift is real evidence about registry ranking, not evidence of trial transfer. Choosing not to exploit leaderboard inversion is both methodologically sound and aligned with the stated integrity boundary.

**Dispute / qualify.** “Two-decimal display noise” is not a sufficient explanation for three unchanged scores. A 0.03 registry-C difference would correspond to about 0.015 aggregate if it transferred unchanged and the trial component stayed fixed—more than one 0.01 display increment. The public subset is only 35% of test, so its registry-pair mix and ranking response may differ from full-test CV, and rounding hides the exact result; but the three 0.67s do not prove the board is insensitive. Likewise, the probe is useful but coarse: two rounded aggregate readings produce components only to about ±0.01, not precise ground truth.

The “registry harness matched within 0.01” is encouraging calibration on one public subset, not proof that repeated CV is unbiased or that all registry gains transfer. Repeated seeds reuse the same 1,146 people, and candidate development also reused them. The local frontier should therefore be treated as a strong but selection-optimistic estimate.

**Missing.** A within-STUDYTYPE monotone re-ranking of a single model cannot improve Harrell C within either stratum: it preserves each stratum’s pair ordering. It only matters when scores from different models are combined or a different ranker is used by study. Thus “within-study ranking” is not, by itself, a reason to submit P28DS; the feature removal is the substantive change and its local result is negative. Also, repository summaries are out of sync: README says 17 phases and names 0.6428 as the best local score, while the newer Phase 18 records report 18 phases and a 0.6463 anchor. Align these before presenting the portfolio.

## 3. Ranked suggestions

### 1. Hold the slot; finish the evidence record (Option 1)

- **Expected score effect:** None immediately; preserves the known 0.67 entry rather than risking a submission with no local support.
- **Effort:** Low.
- **Risk:** Low. The opportunity cost is foregoing a judgment-only trial transfer attempt.
- **Supporting evidence:** Three submissions had identical displayed scores; Phase 18 found no candidate passing its prespecified gates; no trial-labeled validation set exists. The public score is not a reliable fine-grained measure, but that uncertainty does not make an unsupported candidate more likely to help.
- **Locally verifiable before a slot:** Yes, in the relevant sense: no submission is needed. Record the probe’s rounding limits, update the stale phase/score summaries, and retain the current candidate and artifact as the baseline.

### 2. One bounded kernel/Nyström pairwise experiment, for research rather than an automatic submission

- **Expected score effect:** Uncertain; plausibly zero. Even a +0.01 registry-C gain contributes only about +0.005 to the equally weighted aggregate if trial performance is unchanged.
- **Effort:** Medium to high.
- **Risk:** High risk of selecting to reused registry patients; no direct test of trial transfer. A new model family could also fail to reproduce the community result.
- **Supporting evidence:** The community memo reports a kernel/pairwise gain and a Block K result of 0.6519 in its cited recipe evaluation. That result is not this project’s validation and may not reproduce here; it is a reason to consider one faithful replication, not proof of an attainable gain. Avoid broader candidate searches or public-score-tuned weights.
- **Locally verifiable before a slot:** Yes, for registry only. Pre-specify the implementation and panel; compare against the Phase 18 anchor on matched folds and fresh split-seed families. Require a mean paired gain of at least 0.003 C, a positive gain in at least two of three families, and masked-prior C no worse than 0.002 below anchor. Report fold-level paired differences and label them exploratory, not independent confidence intervals. Do not submit unless the gate passes—and passing still does not establish trial benefit.

### 3. Reproduce a discrete-time interval-hazard model only if the goal is a final, clearly labeled research check

- **Expected score effect:** Unknown; budget zero as the central expectation. A registry improvement of 0.01 would mean at most about 0.005 aggregate if the trial half is unchanged.
- **Effort:** High; person-period construction, time-bin choices, and correct treatment of censoring need careful implementation and validation.
- **Risk:** High methodological and selection risk; the local registry result cannot answer whether the model transfers to trial patients.
- **Supporting evidence:** IntervalHazard is listed among the public community learner families, but the reviewed project records do not show a local evaluation. This is a model-family gap, not positive evidence that it will work.
- **Locally verifiable before a slot:** Yes, for registry. Set time bins and censoring rules in advance, compare to the same anchor/folds, and use the same gain and masking gates as suggestion 2. Stop if implementation choices require tuning on the evaluation folds. No pass should be represented as trial validation.

I would not spend a slot on Option 2 as currently framed. P28DS failed its local gate, and within-study ranking alone preserves C-index. Calling the 0.67 submission a protected floor is operationally reasonable only if a lower-scoring re-submission can actually be replaced on the leaderboard; it does not make an unvalidated trial-side guess evidence-backed.

## 4. Approaches from the literature or competition community that we have NOT tried

- **Kernel/Nyström survival ranking and the documented Block K-style ensemble.** Community evidence describes these as strong registry approaches and reports a 0.6519 result for Block K in its recipe evaluation; the repository’s ranker implementation does not include a kernel/Nyström learner. A narrow, faithful local replication is more defensible than another tree or another hand-weighted blend. Any claimed gain must be discounted for the many prior comparisons on the same patients.
- **Discrete-time interval hazard.** This is named in the community evidence as an available survival learner, but no local interval-hazard implementation or result appears in the reviewed records. It is experimentally distinct from ByDay horizon classifiers, though more costly and sensitive to binning/censoring choices.
- **Published per-study model assembly, as a trial-transfer judgment.** The community recipe uses different components/shares by study. Since there are no trial labels, this project cannot locally validate a trial-specific branch or its weights. Within-study rank normalization can make component scales compatible, but it is not itself a ranking gain for one model. If pursued at all, treat it as an explicit judgment call with the risk stated; do not infer success from registry-only gates.

I do not recommend revisiting deeper trees, CatBoost Cox, visit-count features, wide-table TabPFN, public-score-fitted weights, greedy selection, SurvivalPFN membership, or prior-heavy blends: the project records specific negative evidence for these.

## 5. Final recommendation: Option 1, with a narrowly gated Option 3 research check

Choose **Option 1** now. Phase 18 has already tested the most directly motivated schedule-invariance and SurvivalPFN ideas without a pass, and the remaining measured shortfall is on the unobservable trial half. Option 2’s proposed within-study ranking does not fix its negative local feature result. Do not spend a submission slot on it.

If continuing the research portfolio is valuable independent of leaderboard movement, run at most one kernel/Nyström replication with a fixed protocol and the stated local gate; consider interval hazard only afterward if there is a concrete reason and remaining time. A pass would justify documenting a stronger registry candidate, not claiming that it raises the trial score. With no trial labels and only rounded public feedback, there is no evidence-based way to promise a score above 0.67. The candid stopping point is therefore a complete, reproducible portfolio and a held submission slot—not another model chosen to make the public number move.
