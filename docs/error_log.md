# Error log and prevention rules

Operational errors met in this project, with root cause, resolution and the rule adopted to prevent recurrence. Research results live in `docs/experiment_log.md`; this file covers tooling and code failures only. Entries are kept in execution order.

## Kaggle environment

### E1. lifelines cannot be built on Kaggle (Phase 10)

- **Symptom:** the Dependency Manager build failed on `autograd-gamma` build dependencies; the committed run died with `ModuleNotFoundError: No module named 'lifelines'`.
- **Resolution:** the Kaggle fitting function was replaced with a SciPy Efron-ties, L2-penalized Cox implementation; the run completed offline and scored 0.67.
- **Rule:** Kaggle notebooks use only preinstalled packages (numpy, pandas, polars, scipy, scikit-learn, xgboost, catboost) or public offline datasets. lifelines stays in local validation code only.

## Polars 2.x

### E2. `to_pandas()` requires pyarrow (Phase 16)

- **Symptom:** `ModuleNotFoundError: No module named 'pyarrow'` inside `polars.DataFrame.to_pandas()`.
- **Root cause:** polars 2.x routes `to_pandas()` through Arrow; pyarrow is not a project dependency and was not added.
- **Resolution:** prior-table summaries were rewritten as Polars group-bys, crossing to pandas with `to_dict(as_series=False)` — the project-wide pattern.
- **Rule:** never call `.to_pandas()`. Cross Polars results with `pd.DataFrame(frame.to_dict(as_series=False))`.

### E3. `is_in` / `is_between` dtype strictness (Phase 16)

- **Symptom:** `InvalidOperationError: 'is_in' cannot check for Float64 values in List(Int64) data`.
- **Root cause:** the data loader casts every numeric column to Float64; Polars 2.0 no longer coerces set-membership operands implicitly.
- **Resolution:** float literals in masks (`is_in([1.0, 2.0])`, `is_between(1.0, 4.0)`).
- **Rule:** match dtypes in Polars masks on numeric columns — float literals. Equality and ordering comparisons (`==`, `>`) promote automatically and are safe.

## pandas 3.x

### E4. Comparisons between differently-labeled Series raise (Phase 16)

- **Symptom:** `ValueError: Can only compare identically-labeled Series objects` on `s.iloc[i] > s.iloc[j]`.
- **Root cause:** `.iloc[array]` preserves the original index labels, and pandas 3.x raises for any Series-to-Series comparison whose labels are not identical.
- **Resolution:** the pair comparison was rewritten in pure numpy (`risk[i] > risk[j]`).
- **Rule:** compare Series only against scalars or identically-labeled frames; do fancy-indexed vector work in numpy arrays.

### E5. Assigning NaN into integer columns (Phase 12)

- **Symptom:** `LossySetitemError` when masking prior-treatment columns.
- **Resolution:** each column is replaced with a floating-point NaN column before assignment.
- **Rule:** masking frames are float dtype; build them from float panels with `.copy()`.

### E5 extension. int64 count columns and `.loc` strictness (Phase 19)

- **Symptom:** `TypeError: Invalid value 'nan' for dtype 'int64'` on `masked_frame.loc[:, mask_columns] = np.nan`.
- **Root cause:** the three prior-therapy count columns (`PriorMED_n_records`, `PriorRAD_n_records`, `PriorSUR_n_records`) are int64 in the joined panel — Polars `len()`-derived counts stay integral, and pandas keeps int64. The multi-column `.loc` scalar-assignment path demands in-place dtype compatibility, while per-column `df[col] = np.nan` silently upcasts — which is why Phases 16-18 never surfaced it.
- **Resolution:** per-column float64 NaN Series assignment (the E5 pattern), plus a one-time non-float dtype audit print that identified the columns.
- **Rule:** never rely on assignment-path permissiveness for masking; assign explicit float columns. Panel dtypes are not guaranteed to be float.

## Notebook execution patterns (Phase 16)

### E6. Multi-block prediction offset bug

- **Symptom:** `ValueError: Risk must be finite and aligned with outcomes` — the masked-score slice had m rows where n were expected.
- **Root cause:** the combined block layout was `[valid n][masked n][shifted m]` (the masked frame is a copy of valid), but slicing assumed `[valid n][masked m][shifted m]`; the stress slice also read rows from the masked block.
- **Resolution:** `off = 2n if masked else n`; `mask_risk = preds[n:2n]`.
- **Rule:** comment the block layout beside its construction, derive every offset from the block sizes, and assert slice lengths before scoring.

### E7. Panel columns spanning two frames

- **Symptom:** `KeyError: [88 domain columns] not in index` inside the fit loop.
- **Root cause:** panels were built as column-name lists over `features ∪ domain`, but the loop indexed the base `features` frame only.
- **Resolution:** one joined model frame (`panel_features = features.join(domain)`) with width and index asserted at construction.
- **Rule:** when columns come from multiple frames, construct one joined frame and assert its shape; never reference columns across frames inside loops.

### E8. Stale code after edits (process)

- **Symptom:** a rerun reproduced an already-fixed error; an edited function persisted in memory.
- **Root cause:** the kernel caches imported `src/` modules, and the editor can hold unsaved buffers that overwrite on-disk fixes.
- **Rule:** after any assistant edit — reload the notebook from disk, restart the kernel for `src/` changes, and prefer Restart & Run All after a mid-loop failure (shared containers can hold partial state).

### E9. Candidate join duplicated unselected event totals (Phase 21)

- **Symptom:** Section 3 raised `ValueError: columns overlap but no suffix specified` for `SAECOUNT`, `CTCCOUNT`, `MHCOUNT`, and `CMCOUNT`.
- **Root cause:** `anchor_frame` was the full joined feature frame and contained those totals, although they were not in the selected `anchor_columns` model panel. Joining the totals directly therefore duplicated columns.
- **Resolution:** construct the candidate from `anchor_frame[anchor_columns]`, then join the four totals and nine aggregate features; assert the final column order matches the frozen candidate list.
- **Rule:** when extending a selected panel from a broader feature frame, select the exact model columns before joining additions and assert the resulting panel schema.

### E10. Raw and one-hot feature widths confused (Phase 24)

- **Symptom:** `LinePairs.predict()` raised a matrix-multiplication dimension mismatch: the coefficient vector had width 116 while validation data had 197 encoded columns.
- **Root cause:** Section 5 used the raw P28D column count to slice a jointly preprocessed matrix. One-hot encoding expands categorical predictors, so the first 116 encoded columns are not the 116 raw anchor predictors.
- **Resolution:** fit separate fold-safe preprocessing transforms and models for the P28D anchor and the augmented trend panel; each model now predicts from the matching encoded matrix.
- **Rule:** never slice transformed matrices using raw input-column counts. Transform panels separately or map transformed columns explicitly with the fitted transformer's feature names.

## Kaggle pre-submission checklist

1. No lifelines; imports restricted to preinstalled libraries.
2. Dynamic data location; never hardcode test row counts or IDs.
3. Validate the output: exact columns, unique IDs matching the sample submission, finite predictions, read-back check.
4. Internet disabled, CPU accelerator, committed **Save & Run All** version.
5. If a submission ever scores lower, re-submit the previous best version — the floor is protected.
