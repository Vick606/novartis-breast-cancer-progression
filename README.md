# Breast Cancer Progression Prediction

A research portfolio on survival ranking from clinical records collected through Day 99 of treatment. The project explores reproducible feature engineering, censored outcomes and generalization across observational and clinical-trial settings.

The work was developed for the [Novartis Breast Cancer Progression Prediction competition](https://www.kaggle.com/competitions/novartis-breastcancer). It is a research exercise and is not intended for clinical decisions.

## Research question

Can early clinical characteristics and treatment history rank patients by their subsequent risk of disease progression? The competition evaluates concordance separately for registry and trial patients, weighting the two groups equally. The available training cohort contains registry patients only, making trial performance an important uncertainty.

## Work completed

- Audited patient-level and linked clinical tables and examined missingness.
- Built reproducible longitudinal and prior-treatment summaries with pandas and Polars.
- Compared penalized Cox and CatBoost survival baselines with patient-level validation.
- Evaluated feature ablations, missing-prior sensitivity and Cox regularization.
- Produced two offline Kaggle submissions: a SciPy-based penalized Cox model (public 0.67) and shallow XGBoost survival boosting (public 0.67, no improvement).

## Results

| Evaluation | Result | Scope |
|---|---:|---|
| Fixed-penalty Cox, Phase 9 | 0.6122 | Mean registry validation C-index across two repeated five-fold splits |
| Submission 01 | 0.67 | Public Kaggle score reported by the participant |
| Submission 02 (XGBoost) | 0.67 | Public Kaggle score reported by the participant; no improvement over Submission 01 |

The scores use different populations and are not directly comparable. Repeated validation reuses patients, and feature choices were informed by earlier experiments. Trial performance remains unknown locally.

## Project map

| Location | Purpose |
|---|---|
| `src/` | Data loading, feature engineering, modeling and validation helpers |
| `notebooks/` | Phase-by-phase research notebooks, reviewed before publication |
| `kaggle/` | Offline submission materials |
| `docs/` | Research methodology, findings and roadmap |
| `pyproject.toml`, `uv.lock` | Python environment and dependency lock |

Some working files remain local until their contents and competition sharing terms have been reviewed.

## Reproduce locally

Install [uv](https://docs.astral.sh/uv/) and run from the project root.

```powershell
uv sync --locked
.\.venv\Scripts\Activate.ps1
```

Obtain the data from the competition after accepting its rules and place the downloaded files under `novartis-breastcancer/`. The repository does not redistribute the dataset. Notebook execution uses the project environment and the local data directory.

## Research documentation

- [Competition brief](docs/competition.md)
- [Data pipeline](docs/data_pipeline.md)
- [Data audit](docs/data_audit.md)
- [Missingness and coding](docs/missingness.md)
- [Feature engineering](docs/feature_engineering.md)
- [Feature coverage](docs/feature_coverage.md)
- [Survival evaluation](docs/survival_evaluation.md)
- [Experiment log](docs/experiment_log.md)
- [Methodology](docs/methodology.md)
- [Research review](docs/research_review.md)
- [Findings and limitations](docs/findings.md)
- [Research roadmap](docs/roadmap.md)

## Attribution

The competition and its data are provided by Novartis through Kaggle. Research references and related public work are credited in the research review. Third-party papers and competition data are excluded from this repository.
