# AGENTS.md

Conventions for AI coding agents and human collaborators in this repository.
Read this before changing anything. The research record (`PROGRESS.md`,
`docs/experiment_log.md`) is the source of truth for what has been tried.

## Project in one paragraph

Research portfolio for the Novartis Breast Cancer Progression Prediction
Kaggle competition: ranking patients by progression risk from history plus the
first 99 days of treatment. The metric averages Harrell's C computed within
each study stratum (registry, trial); training labels are registry-only, so
trial performance is a structural blind spot. The project's method is
evidence-gated: prespecified rules, paired folds, fresh seeds, and a "hold"
that is always an acceptable outcome. Current state: `docs/findings.md`.

## Role split (strict)

- Agents **write** code, notebooks and docs; agents **never execute** notebooks,
  model fits, installs, or heavy computation. The user runs everything in the
  project `.venv` and hands back saved outputs.
- Agents never run `git commit`/`git push`. They provide paste-ready commands;
  the user commits and pushes.
- After any edit: remind the user to save (Ctrl+S) and reload the file from
  disk. The notebook kernel caches imported `src/` modules — module changes
  require a kernel restart; a mid-loop failure can leave stale state, so prefer
  Restart & Run All after failures.
- Review loop: when the user says "done", verify the saved notebook (execution
  counts present, no error outputs, key printed lines) and the `experiments/`
  artifacts (row counts, `decision.json` matching the prespecified rule) before
  interpreting results.

## Repository boundaries

- Committed: `README.md`, `PROGRESS.md`, `TOMORROW_PLAN.md`,
  `findings_summary.md`, `pyproject.toml`, `uv.lock`, `AGENTS.md`,
  `CITATION.cff`, `docs/`, `src/`, `tests/`.
- **Gitignored by design — never `git add -f`:** `novartis-breastcancer/`
  (competition data), `experiments/` (scores, OOF ranks, decision records),
  `notebooks/*.ipynb`, `kaggle/*.ipynb` and `kaggle/*_cells.md`, root
  `*.ipynb`, `outputs/`, `sources/`, caches.
- Never copy patient-level values (IDs joined to outcomes/predictions) into
  any committed file. Aggregate statistics only.
- `PROGRESS.md` and `docs/experiment_log.md` are the master record: update them
  after every phase review, in the established section style.

## Commit discipline

- One commit per file, conventional style (`docs:`, `feat:`, `chore:`,
  `refactor:`), specific enough to reference on its own.
- `pyproject.toml` + `uv.lock` commit together (manifest/lock pair); this is
  the only permitted exception.
- Research phases produce docs-only commits; code changes are `feat:`/`fix:`.

## Research discipline (non-negotiable)

- Prespecify decision rules and gates **before** fitting; state them verbatim in
  the notebook title or settings cell; persist the outcome to `decision.json`.
  Never renegotiate a gate after seeing results.
- Fresh split seeds only. Used so far (never reuse): 42, 123, 2026, 21, 202,
  777, 31, 404, 909, 77, 333, 888, 101, 271, 919, 11, 211, 311, 19, 1907,
  2607, 1601, 1602, 1603, 5301, 5302, 5303, 6201, 6202, 6203.
- All comparisons paired on identical folds; re-estimate any anchor within the
  same notebook run — never compare against numbers borrowed from earlier phases.
- No weights or hyperparameters fitted to public-leaderboard history. No
  leaderboard-inversion techniques (see `docs/trial_transfer_study.md` §1).
- Kaggle notebooks: offline, CPU, preinstalled libraries only (numpy, pandas,
  polars, scipy, scikit-learn, xgboost, catboost — **never lifelines, never
  torch**), dynamic data location, no hardcoded test sizes, deterministic
  models, validated `submission.csv` output, user performs Save & Run All and
  submits. An agent never claims a public score; the user reports it.

## Notebook conventions

- One markdown cell before every code cell: what it does and why.
- First cell: environment check — project-root discovery, `.venv` assertion,
  required artifacts exist. Fail fast.
- Kernelspec "Python 3 (.venv)"; nbformat 4, minor 4.
- Self-checks before heavy fits: numerical gradient checks, metric-engine
  assertions against `competition_score`, dtype audits where pandas is strict.
- Artifacts: `experiments/<phase>_<topic>/` with `fold_scores.csv`,
  `summary.csv`, `settings.json`, `decision.json`, `oof_ranks_<seed>.csv`.
- Naming: local `notebooks/NN_<topic>.ipynb`; Kaggle
  `kaggle/NN_submission_<k>_<model>.ipynb` (+ optional `_cells.md` guide).

## Environment pitfalls (failures already paid for — details in `docs/error_log.md`)

- **pandas 3.x:** Series-to-Series comparisons raise unless labels are
  identical (use numpy for fancy-indexed vector work); assigning NaN into
  int columns raises — mask with per-column explicit `float64` NaN Series.
- **Polars 2.x:** never `.to_pandas()` (requires pyarrow, not a dependency) —
  cross with `pd.DataFrame(frame.to_dict(as_series=False))`; `is_in`/`is_between`
  need matching dtypes and the loader casts everything to Float64, so use
  float literals.
- **lifelines** is local-validation-only (competition metric, Cox baselines);
  it cannot be built on Kaggle.
- Windows HF-cache symlink warnings and tqdm/IPython warnings are cosmetic.

## Validation without running

There is no CI. Validate changes with: `python -m py_compile` for modules, the
JSON/compile one-liner for notebooks, and small assert-based self-check cells.
Heavy verification happens when the user runs the notebook.
