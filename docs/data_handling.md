# Data handling and governance

## Competition data

- Source: Novartis Breast Cancer Progression Prediction (Kaggle). Subject to
  the competition rules; obtained only by participants who accepted them.
- Local location: `novartis-breastcancer/` — **gitignored and never
  redistributed from this repository**. A fresh clone must obtain the data
  from the competition page itself.
- The raw CSVs are read-only through the pipeline (`src/data.py`,
  `src/features_polars.py`); no project code ever writes to them.

## Patient-level artifacts

- Generated locally only: `experiments/**` (fold scores, out-of-fold ranks
  keyed by USUBJID, decision records), interactive notebook outputs, and
  downloaded Kaggle runs.
- All of these are gitignored. They are never committed, never force-added
  (`git add -f` is prohibited), and never pasted into committed documents.
- OOF rank files contain patient identifiers joined to predictions — treat
  them as sensitive even though they carry no labels.

## What is shareable

- Committed content: methodology, documentation, source code, and aggregate
  statistics (mean C-index, fold counts, coverage counts). No patient-level
  records exist in the committed tree.
- Kaggle notebooks are published through Kaggle separately (with the
  competition's sharing terms in mind), not from this repository. Before
  publishing solution notebooks more broadly, review the current competition
  sharing rules; the repository itself contains no data or per-patient output.

## Kaggle submission compliance

- Submissions run offline (internet disabled), CPU-only, using preinstalled
  libraries or public offline datasets attached as notebook inputs.
- No external patient data, no credentials, no network calls at runtime.
- Output `submission.csv`: exactly `USUBJID` and `prediction`, finite values,
  IDs validated against `sample_submission.csv`, read back after writing.

## Third-party code and attribution

- Community recipes re-implemented in `src/rankers.py` and `src/domain.py`
  derive from public Apache-2.0 notebooks (caoyupeng, prvsiyan, kalidenaiarys,
  Roman M, AlekseiProvorov, Malyshev Danil, goodpjw2008). Full credits:
  `docs/community_evidence.md` §7. Attribution comments are preserved in the
  adapted code and must be kept in any future adaptation.
- SurvivalPFN v0.1 (Apache 2.0, Shi-ang Qi, Vahid Balazadeh et al.) was used
  for Phase 18 validation only; no submission uses it, and no model weights are
  stored in this repository.
- TabPFN references appear only in community analysis documents; no TabPFN
  code, wheels or checkpoints are included.

## Environment and secrets

- No secrets, tokens, or API keys exist anywhere in this repository. Kaggle
  authentication lives in the user's browser/account and never in a notebook.
- Dependencies are pinned with uv (`pyproject.toml` + `uv.lock`); install with
  `uv sync --locked`. The Hugging Face checkpoint cache for SurvivalPFN sits
  outside the repository (`~/.cache/survivalpfn`) and is never committed.
