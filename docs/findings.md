# Findings and limitations

**Status:** research state after Phase 24 (24 phases, 5 reported Kaggle submissions, 1 probe decomposition). Live records: `PROGRESS.md` and `docs/experiment_log.md`; per-experiment detail: `docs/experiment_log.md` and `experiments/` (local). Competition runs to March 2027.

## Competition and data

- The metric is the mean of Harrell's C-index computed **separately within each study stratum** (registry, trial) and averaged equally — invariant to cross-stratum score shifts; only within-stratum ranking matters.
- Training contains **registry patients only**: 1,146 patients, 606 progression events, day-99 landmark (all follow-up > 99). The hidden test holds ≈920 patients (≈574 registry + ≈346 trial). **The trial half of the metric is a structural blind spot** — no trial labels exist anywhere, locally or publicly.
- Missingness is structured: blank coded breakdowns can mean "no recorded events" or "pruned terms"; unknown codes (ETHNIC 97/98, HISTGRAD 99) must stay distinct from missing measurements.

## Feature findings

- **Domain-feature extensions were the only confirmed lever**: faded therapy recency, liver-metastasis products and biology composites (adapted from public Apache-2.0 recipes) added **+0.0133 paired registry C, 12/15 folds** (Phase 16). They are in the final anchor panel.
- Staging day (`STAGEINITDAY`) improved the compact panel on 13–14/15 folds (Phase 13) — kept.
- QoL composites were neutral (−0.001, 6/15 folds) — dropped (Phase 17).
- The ECOG maximum statistic costs almost nothing on registry (−0.0017 when removed, Phase 18). Published trial-menu rationale says visit-count-dependent maxima should transfer worse to protocol-driven schedules; that rationale is untestable here, so the claim stays a judgment, not a finding.
- Prior-treatment features help registry ranking but are the main transfer risk: masking them costs ~0.006–0.01 aggregate across phases, and trial-side availability differs.
- Visit counts and schedule features are a documented transfer trap ("they follow the protocol or the clinic, not the disease") — excluded from all panels.
- Phase 24 tested five robust ECOG/vital-sign slopes requiring at least three observed days. Mean paired plain-C gain was +0.000605 (positive on 2/3 seed families); the frozen gate required +0.003, so the block was held.

## Model findings

- **The balanced pairwise logistic (l2 0.30, 116-predictor P28D panel) is the strongest single model**: 0.6402 / 0.6428 / 0.6463 / 0.6443 mean registry C across **four independent split-seed families** (Phases 16–19). It was Submission 3's candidate.
- XGBoost `survival:cox` (250 rounds) is competitive (0.6270–0.6288) but below the pair logistic; it was Submission 2. CatBoost Cox lost every Phase 5 comparison.
- Community ledger results that did **not** replicate here: stumps-over-depth-2 (+0.0063 there, −0.002 here), deeper trees (negative), kernel/Nyström over the anchor (+0.0109 there for kernel-over-ridge-Cox; **−0.032 here**, Phase 19).
- The independently rebuilt compact clinical Cox/XGBoost recipe failed Phase 20's prespecified comparison against the pair-logistic anchor: mean paired plain gain −0.0199, prior-masked gain −0.0257, and trial-like registry-proxy gain −0.0205; 0/3 seed families had positive plain gain. It was held, not submitted.
- Phase 21's alias-harmonized candidate (four supplied event totals, sparse-code family sums/counts, and combined therapy count) also failed its prespecified comparison: mean paired plain gain −0.0013, prior-masked gain −0.0024, and trial-like registry-proxy gain −0.0034; plain gain was positive in 1/3 seed families. It was held, not submitted.
- Phase 22's 50/50 pair-logistic/interval-hazard blend failed three of four frozen criteria: mean plain gain +0.001052 (2/3 positive seed families), prior-masked gain −0.008250, and trial-like registry-proxy gain −0.002708. The saved decision remains `hold_no_candidate_passed`. The user reports that this candidate scored **0.68** publicly, up from 0.67; the attached run-output snapshot was empty, so this is not independently audited. It is one rounded leaderboard observation, not evidence that the local gate or a trial-transfer hypothesis passed.
- Phase 23 AFT alone lost to its refit incumbent (mean plain gain −0.003804). Its fixed 50/50 blend gained +0.001221, positive in 3/3 seed families and within masked/proxy limits, but below the frozen +0.002 plain-gain gate. Both candidates were held.
- Phase 24's P28D-plus-trends candidate gained +0.000605 plain C, +0.000442 masked C and +0.000556 on the trial-like registry proxy, with positive plain gain in 2/3 seed families. It missed the frozen +0.003 plain-C threshold and was held.
- Equal-weight blends tie the single pair logistic (Phase 17: +0.0001 plain, −0.0006 masked). Blends help only with genuine disagreement — and **disagreement with worse accuracy is noise**: SurvivalPFN (0.6090 plain, ρ≈0.72, Phase 18) and the kernel member (0.6121, ρ≈0.71, Phase 19) both failed prespecified gates and dragged their blends down.
- Equal weights beat board-searched weights in the community's own 5/5 fold test; no leaderboard-fitted weights were ever used here.

## Validation and leaderboard findings

- **The local registry harness is calibrated**: Phase 17 OOF 0.6428 ≈ the hidden-test registry half 0.64 measured by probe (±0.01).
- Probe decomposition of Submission 3: **registry 0.64 / trial 0.70**. The trial half carries the larger gap to the published frontier (~0.76); the local stress and pseudo-trial proxies were conservative against the actual trial C.
- **Submissions 1–3** (three model families, each with local registry gains) all printed public 0.67. The user reports **Submissions 4 and 5 each printed 0.68**; Submission 5 used the fixed AFT/incumbent blend and tied, not improved on, Submission 4. Its attached output snapshot was empty, so the score is not independently audited. These rounded aggregate scores do not establish whether registry or trial ranking moved.
- The legitimate published frontier is **0.71–0.73 aggregate** (Rank-1 notebook 0.72–0.73, decomposed ≈ registry 0.66 / trial 0.76); the trial half saturates near 0.76–0.78 across all public recipes.
- **The public board's top (~0.80–0.84) is a leaderboard-inversion artifact**: rebuilding ~285 public recipes and inferring hidden outcomes from printed scores (Gibbs sampler), whose own authors state the gain belongs to public-board patients and the private board will score clearly lower. This technique was deliberately not used — an integrity boundary, and self-defeating on the private board.
- **Prespecified gates did not identify a candidate**: seven consecutive rounds (Phases 18–24) failed their frozen gates. Phase 22 nevertheless produced the user-reported 0.68 public score after an explicit exploratory override; its frozen local result remains a failure.

## Limitations

- Registry-only validation; trial performance cannot be measured here. Masking, cr and pseudo-trial axes are proxies, not measurements.
- Repeated splits reuse the same 1,146 patients, and feature/model choices were informed by earlier experiments on that data. All local numbers are exploratory and selection-optimistic.
- C-index measures ranking only; scores are uncalibrated risks. No clinical utility is claimed; this is not for care decisions.
- Single cohort, competition data under its own rules; no external validation.
- The public board is a two-decimal, 35% aggregate, currently topped by inversion artifacts — a weak signal by construction.

## Current position

- Recorded best: **public 0.68** (Submissions 4 and 5, user-reported); submissions 1–3 each reported 0.67. Treat the scores as rounded and not independently audited; Submission 5 tied the prior best.
- The user reports three submissions are allowed per day and the best two count for final scoring. This replaces the earlier self-imposed lifetime cap; it creates room for distinct, pre-specified explorations but does not remove public/private leaderboard uncertainty.
- Phases 23 and 24 completed with clean local notebook runs but no candidate passing its frozen gate. The user reports Submission 5, an explicit exploratory override using the AFT/incumbent blend, scored 0.68 and tied Submission 4; the attached output snapshot was empty. Trial performance remains unknown.
- The portfolio deliverable: reproducible pipeline (`src/`), 24 local phase notebooks, five reported Kaggle submissions, a 16-document research record, the E1–E10 error log with prevention rules, community/leaderboard analysis, an independent model review (`docs/copilot_review.md`), and this findings summary.
