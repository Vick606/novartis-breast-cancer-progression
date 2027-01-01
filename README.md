<div align="center">

# 🎗️ Breast Cancer Progression Prediction

### Ranking risk of disease progression from the first 99 days of treatment

*A research portfolio for the [Novartis Breast Cancer Progression Prediction](https://www.kaggle.com/competitions/novartis-breastcancer) competition — survival analysis, transfer-robust validation, and honest negative results.*

[![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![uv](https://img.shields.io/badge/uv-locked%20environment-7C3AED?style=flat-square)](uv.lock)
[![Polars](https://img.shields.io/badge/Polars-feature%20engineering-CD4910?style=flat-square&logo=polars&logoColor=white)]
[![scikit-learn](https://img.shields.io/badge/scikit--learn-preprocessing-F7931E?style=flat-square&logo=scikit-learn&logoColor=white)]
[![XGBoost](https://img.shields.io/badge/XGBoost-survival%20boosting-2E7D6B?style=flat-square)]
[![SciPy](https://img.shields.io/badge/SciPy-pair%20logistic%20fit-8CAAE6?style=flat-square&logo=scipy&logoColor=white)]
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/status-research%20portfolio-lightgrey?style=flat-square)]

**Best reported public Kaggle score 0.68** · five submissions · **best local registry validation C-index 0.6463** · **24 experiment phases** · up to three submissions/day; best two count for final (user-reported)

</div>

---

## 🧭 Research question

> Can a patient's history plus their first 99 days on treatment rank them by risk of disease progression — and does that ranking survive the shift from an observational registry to a tightly controlled clinical trial?

The competition scores the **mean of Harrell's C-index computed separately within each study stratum** (registry and trial, equal weight). Training contains **1,146 registry patients only** (606 progression events), so trial performance is a structural blind spot: every local number in this repository is a registry estimate, and the masking, stress and pseudo-trial axes are proxies — not measurements.

## 📊 Results ledger

| Evaluation | Score | Scope |
|---|---:|---|
| Fixed-penalty Cox (Phase 9) | 0.6122 | Mean registry validation C, two repeated five-fold seeds |
| Balanced pair logistic (Phases 16–18) | **0.6463** | Mean registry validation C; replicated 0.6402 / 0.6428 / 0.6463 across three split-seed families |
| Phase 22 pair-logistic + interval-hazard blend | 0.6446 | Mean plain registry C; mean gain +0.00105, but frozen masking/proxy gate failed |
| Phase 23 AFT and fixed AFT/incumbent blend | hold | Best blend gain +0.00122; below frozen +0.002 plain-C threshold |
| Phase 24 clinical trends | hold | Mean plain-C gain +0.00060; below frozen +0.003 threshold |
| Phase 18 trial-transfer gates | hold | SurvivalPFN, schedule-invariant panel and their blends: none passed prespecified gates |
| Submission 01 — SciPy penalized Cox | 0.67 | Public leaderboard (participant-reported) |
| Submission 02 — XGBoost `survival:cox` | 0.67 | Public leaderboard (participant-reported) |
| Submission 03 — balanced pair logistic | 0.67 | Public leaderboard (participant-reported) |
| Submission 04 — pair logistic + interval hazard | **0.68** | Public leaderboard (user-reported; Kaggle run artifacts not independently audited) |
| Submission 05 — AFT + pair-logistic + interval-hazard blend | **0.68** | Public leaderboard (user-reported; ties Submission 04, output snapshot empty) |
| Score decomposition (probe) | registry 0.64 / trial 0.70 | Reversed-order probe of Submission 3; ±0.01, public board |

> [!NOTE]
> **What the leaderboard scores do—and do not—show.** Submissions 1–3 printed **0.67**; the user reports Submissions 4 and 5 each printed **0.68**. Submission 5 ties rather than improves on Submission 4; its attached output snapshot was empty, so record the result as user-reported. Neither rounded aggregate score proves the trial stratum improved: the Phase 22 and 23 candidates failed their frozen local gates, and the earlier probe measured Submission 3 at **registry 0.64 / trial 0.70** (±0.01), leaving trial performance the central uncertainty ([method](docs/community_evidence.md)).

## 🔬 What's inside

- 🧬 **Transfer-disciplined feature panel** — 116 predictors (28 compact clinical + 88 domain extensions): faded therapy recency, liver-metastasis products, biology composites; visit counts and schedule features deliberately excluded as care-setting signals
- ⚖️ **Prespecified decision rules** — candidates and gates fixed before runs; rule, candidate list and outcome persisted to `decision.json` (auditable pre-specification, no post-hoc gate changes)
- 🔁 **Dual-engineering feature parity** — Polars and pandas pipelines verified equal to 1e-9 on raw values, IDs, nulls and features
- 🎯 **Community recipe replication** — Apache-2.0 domain ideas and the balanced pairwise loss re-implemented locally; the pair enumeration reproduced the documented 424,721 comparable pairs and matched the competition scorer to 1e-9
- 🛡️ **Transfer-robust validation** — prior-treatment masking, protocol-like stress shifts, pseudo-trial eligibility, event × follow-up-quartile folds
- 📉 **Documented negative results** — the stumps-over-depth-2 gain did not replicate; QoL composites were neutral; the four-member blend failed the masking gate on two independent split families
- 🛠️ **Operational error log** — E1–E10 environment, framework and notebook failures with root causes and prevention rules ([`docs/error_log.md`](docs/error_log.md))

## 🧪 Pipeline

```mermaid
flowchart LR
    A["Raw CSVs<br/>(unchanged)"] --> B["Data audit &<br/>missingness rules"]
    B --> C["Polars feature builder<br/>(pandas parity ≤ 1e-9)"]
    C --> D["Fold-safe preprocessing<br/>encode · impute · scale"]
    D --> E["Survival rankers<br/>Cox · XGBoost · pair logistic"]
    E --> F["Repeated CV + masking<br/>+ stress / pseudo-trial"]
    F --> G["Offline Kaggle notebooks<br/>deterministic, no internet"]
```

## 🛠️ Tech stack

| Layer | Tools | Role in this project |
|---|---|---|
| Environment | Python 3.14, [uv](https://docs.astral.sh/uv/) (locked) | Reproducible project virtual environment |
| Data engineering | **Polars**, pandas, NumPy | Feature construction with verified dual-engineering parity |
| Modeling & optimization | **SciPy** (L-BFGS-B), **scikit-learn**, **XGBoost** | Balanced pair logistic (final submission model); fold-safe preprocessing; survival boosting experiments |
| Survival metrics & baselines | **lifelines** (local validation), SciPy Cox (Kaggle) | Competition Harrell's C-index; penalized Cox baselines |
| Evaluated, not adopted | CatBoost | Lost to XGBoost and Cox in the Phase 5 comparisons |
| Dev tools | pytest, ruff, Jupyter | Test scaffold, linting, phase notebooks |

## 🧭 Validation discipline

- Fold-safe preprocessing — encoding, imputation, scaling and constant removal fitted inside training folds only
- Three split families for candidate decisions; fresh unused seeds for the final selection
- Every candidate scored four ways: plain C, prior-masked C, stress C, pseudo-trial C
- Keep the current best (0.68) protected. The user reports up to three submissions are allowed daily and the best two are used for final scoring; this allowance is capacity, not a quota, and scores are not used to tune weights.
- Kaggle artifacts run offline, CPU-only, deterministic, with dynamic test sizes and output validation

## 🎯 Submission strategy

The project owner reports that the competition permits **three submissions per day** and uses the **best two submissions for the final result**; check Kaggle's current rules/UI before final selection. This makes controlled exploration worthwhile: submit distinct, pre-specified candidates rather than near-identical hyperparameter variants, retain the current 0.68 entry, and record every public result as rounded leaderboard evidence—not as trial validation. A lower-scoring entry should not displace either of the two current best entries under this reported selection rule.

## 📁 Project map

| Location | Contents |
|---|---|
| `src/` | Data loading, feature engineering, domain extensions, rankers, validation harness |
| `notebooks/` | Phase-by-phase research notebooks (local; unpublished pending sharing review) |
| `kaggle/` | Offline submission notebooks and copy-paste guides (local) |
| `docs/` | Methodology, findings, experiment log, community evidence, error log, roadmap |
| `experiments/` | Local validation artifacts — scores, OOF predictions, decision records (gitignored) |
| `pyproject.toml`, `uv.lock` | Environment and dependency lock |

<details>
<summary>🚀 <b>Reproduce locally</b></summary>

Install [uv](https://docs.astral.sh/uv/) and run from the project root:

```powershell
uv sync --locked
.\.venv\Scripts\Activate.ps1
```

Obtain the data from the competition after accepting its rules and place the downloaded files under `novartis-breastcancer/`. The repository does not redistribute the dataset. Notebook execution uses the project environment and the local data directory.

</details>

<details>
<summary>📚 <b>Research documentation</b></summary>

| Document | Contents |
|---|---|
| [`docs/competition.md`](docs/competition.md) | Competition brief and evaluation |
| [`docs/data_pipeline.md`](docs/data_pipeline.md) | Data pipeline |
| [`docs/data_audit.md`](docs/data_audit.md) | Data audit |
| [`docs/missingness.md`](docs/missingness.md) | Missingness and coding |
| [`docs/feature_engineering.md`](docs/feature_engineering.md) | Feature engineering |
| [`docs/feature_coverage.md`](docs/feature_coverage.md) | Feature coverage |
| [`docs/survival_evaluation.md`](docs/survival_evaluation.md) | Survival evaluation |
| [`docs/experiment_log.md`](docs/experiment_log.md) | Experiment log |
| [`docs/methodology.md`](docs/methodology.md) | Methodology |
| [`docs/research_review.md`](docs/research_review.md) | Research review |
| [`docs/findings.md`](docs/findings.md) | Findings and limitations |
| [`docs/roadmap.md`](docs/roadmap.md) | Research roadmap |
| [`docs/community_evidence.md`](docs/community_evidence.md) | Leaderboard decomposition and Rank-1 recipe analysis |
| [`docs/error_log.md`](docs/error_log.md) | Error log and prevention rules |

</details>

## ⚖️ Limitations & attribution

**Limitations** — This is a ranking exercise for a competition; it is not meant for decisions about anyone's care. No training patient is from the trial cohort, so trial performance cannot be measured locally. Feature and model choices were informed by earlier experiments on the same registry patients; reported validation is exploratory.

**Attribution** — The competition and data are provided by Novartis through Kaggle. Community domain ideas and recipes re-implemented here are from caoyupeng, prvsiyan, kalidenaiarys, Roman M, AlekseiProvorov, Malyshev Danil and goodpjw2008 (all public under Apache 2.0, credited in [`docs/community_evidence.md`](docs/community_evidence.md)). Methodology references: TRIPOD+AI, PROBAST+AI and BMJ clinical-prediction guidance — see [`docs/research_review.md`](docs/research_review.md). This repository's own code and documentation are released under the Apache License 2.0 ([`LICENSE`](LICENSE)); adapted community code retains its Apache-2.0 attribution notices.

---

<div align="center">

*Research in progress — competition entry deadline 2027-03-11, final submission 2027-03-18.*

</div>
