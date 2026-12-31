# Findings and limitations

**Status:** final research state as of 31 December 2026 (21 phases, 3 Kaggle submissions, 1 probe decomposition). Live records: `PROGRESS.md` and `docs/experiment_log.md`; per-experiment detail: `docs/experiment_log.md` and `experiments/` (local). Competition runs to March 2027.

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

## Model findings

- **The balanced pairwise logistic (l2 0.30, 116-predictor P28D panel) is the strongest single model**: 0.6402 / 0.6428 / 0.6463 / 0.6443 mean registry C across **four independent split-seed families** (Phases 16–19). It was Submission 3's candidate.
- XGBoost `survival:cox` (250 rounds) is competitive (0.6270–0.6288) but below the pair logistic; it was Submission 2. CatBoost Cox lost every Phase 5 comparison.
- Community ledger results that did **not** replicate here: stumps-over-depth-2 (+0.0063 there, −0.002 here), deeper trees (negative), kernel/Nyström over the anchor (+0.0109 there for kernel-over-ridge-Cox; **−0.032 here**, Phase 19).
- The independently rebuilt compact clinical Cox/XGBoost recipe failed Phase 20's prespecified comparison against the pair-logistic anchor: mean paired plain gain −0.0199, prior-masked gain −0.0257, and trial-like registry-proxy gain −0.0205; 0/3 seed families had positive plain gain. It was held, not submitted.
- Phase 21's alias-harmonized candidate (four supplied event totals, sparse-code family sums/counts, and combined therapy count) also failed its prespecified comparison: mean paired plain gain −0.0013, prior-masked gain −0.0024, and trial-like registry-proxy gain −0.0034; plain gain was positive in 1/3 seed families. It was held, not submitted.
- Equal-weight blends tie the single pair logistic (Phase 17: +0.0001 plain, −0.0006 masked). Blends help only with genuine disagreement — and **disagreement with worse accuracy is noise**: SurvivalPFN (0.6090 plain, ρ≈0.72, Phase 18) and the kernel member (0.6121, ρ≈0.71, Phase 19) both failed prespecified gates and dragged their blends down.
- Equal weights beat board-searched weights in the community's own 5/5 fold test; no leaderboard-fitted weights were ever used here.

## Validation and leaderboard findings

- **The local registry harness is calibrated**: Phase 17 OOF 0.6428 ≈ the hidden-test registry half 0.64 measured by probe (±0.01).
- Probe decomposition of Submission 3: **registry 0.64 / trial 0.70**. The trial half carries the larger gap to the published frontier (~0.76); the local stress and pseudo-trial proxies were conservative against the actual trial C.
- **Three submissions across three model families, each ~+0.01 local improvement, all printed public 0.67.** The independent review's qualified verdict stands: two-decimal display noise alone does not explain it; the public 35% subset and selection-optimism in reused-patient CV do part of the work. Local numbers are strong but optimistic.
- The legitimate published frontier is **0.71–0.73 aggregate** (Rank-1 notebook 0.72–0.73, decomposed ≈ registry 0.66 / trial 0.76); the trial half saturates near 0.76–0.78 across all public recipes.
- **The public board's top (~0.80–0.84) is a leaderboard-inversion artifact**: rebuilding ~285 public recipes and inferring hidden outcomes from printed scores (Gibbs sampler), whose own authors state the gain belongs to public-board patients and the private board will score clearly lower. This technique was deliberately not used — an integrity boundary, and self-defeating on the private board.
- **Prespecified-gate discipline worked**: four consecutive gated rounds (Phases 18–21) failed to find a candidate that justified a submission; the slot was held rather than spent on unsupported candidates.

## Limitations

- Registry-only validation; trial performance cannot be measured here. Masking, cr and pseudo-trial axes are proxies, not measurements.
- Repeated splits reuse the same 1,146 patients, and feature/model choices were informed by earlier experiments on that data. All local numbers are exploratory and selection-optimistic.
- C-index measures ranking only; scores are uncalibrated risks. No clinical utility is claimed; this is not for care decisions.
- Single cohort, competition data under its own rules; no external validation.
- The public board is a two-decimal, 35% aggregate, currently topped by inversion artifacts — a weak signal by construction.

## Current position

- Recorded best: **public 0.67** (Submissions 1–3 identical). The 0.67 entry is the kept board score; regressions are recoverable by re-submission.
- The submission slot is **held**. The three-slot discipline is exhausted and no gate-passing candidate remains.
- What would justify resuming competition: a new evidence-backed lever that passes prespecified local gates, or external trial-side data (none exists). Nothing else.
- The portfolio deliverable: reproducible pipeline (`src/`), 21 phase notebooks (local), three offline submission notebooks, a 16-document research record, the E1–E9 error log with prevention rules, community/leaderboard analysis, an independent model review (`docs/copilot_review.md`), and this findings summary.
