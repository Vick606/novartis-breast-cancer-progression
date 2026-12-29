"""Nested validation for a small, fixed Cox penalty grid."""

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from sklearn.model_selection import StratifiedKFold

from src.modeling import FEATURE_SETS, REPEATED_FEATURE_SETS, competition_score, prepare_fold
from src.robustness import GROUPS

PRIOR = GROUPS["prior_treatment"]
CANDIDATES = {
    "longitudinal": FEATURE_SETS["longitudinal"],
    "longitudinal_plus_prior": FEATURE_SETS["longitudinal"] + PRIOR,
    "full": REPEATED_FEATURE_SETS["extended_compact"],
}
PENALTIES = (0.03, 0.1, 0.3, 1.0)


def fit_cox(x_train, x_valid, outcomes, penalty):
    duration = outcomes["PROGRESSDAY"].to_numpy(dtype=float) - 99
    if (duration <= 0).any():
        raise ValueError("Follow-up must be positive after Day 99")
    names = [f"x{i}" for i in range(x_train.shape[1])]
    frame = pd.DataFrame(x_train, columns=names)
    frame["duration"] = duration
    frame["event"] = outcomes["PROGRESS"].to_numpy(dtype=int)
    model = CoxPHFitter(penalizer=penalty)
    model.fit(frame, duration_col="duration", event_col="event")
    return model.predict_log_partial_hazard(pd.DataFrame(x_valid, columns=names)).to_numpy()


def nested_cox(features, outcomes, study_type, outer_folds, seed=2026,
               penalties=PENALTIES, fixed_penalty=0.1):
    """Tune penalties in inner folds and evaluate on untouched outer folds."""
    if not features.index.equals(outcomes.index) or not features.index.equals(study_type.index):
        raise ValueError("Patient alignment mismatch")
    inner_rows, outer_rows, selected = [], [], []
    oof = {}
    for name, columns in CANDIDATES.items():
        predictions = {key: np.full(len(features), np.nan)
                       for key in ("tuned", "fixed", "tuned_masked_prior", "fixed_masked_prior")}
        for fold, (tr, va) in enumerate(outer_folds, 1):
            x, y, strata = features.iloc[tr], outcomes.iloc[tr], study_type.iloc[tr]
            inner = StratifiedKFold(n_splits=3, shuffle=True, random_state=seed + fold)
            fold_scores = {p: [] for p in penalties}
            for inner_fold, (it, iv) in enumerate(inner.split(x, y["PROGRESS"]), 1):
                a, b = prepare_fold(x.iloc[it], x.iloc[iv], columns, category_policy="full")
                for penalty in penalties:
                    risk = fit_cox(a, b, y.iloc[it], penalty)
                    score = competition_score(y.iloc[iv], risk, strata.iloc[iv])
                    fold_scores[penalty].append(score)
                    inner_rows.append({"configuration": name, "outer_fold": fold,
                                       "inner_fold": inner_fold, "penalty": penalty,
                                       "c_index": score})
            best = max(penalties, key=lambda p: (np.mean(fold_scores[p]), p))
            selected.append({"configuration": name, "outer_fold": fold, "penalty": best})
            valid = features.iloc[va][columns].astype(float)
            masked = valid.copy()
            masked.loc[:, [c for c in PRIOR if c in columns]] = np.nan
            combined = pd.concat([valid, masked], ignore_index=True)
            a, b = prepare_fold(x, combined, columns, category_policy="full")
            for label, penalty in (("tuned", best), ("fixed", fixed_penalty)):
                risk = fit_cox(a, b, y, penalty)
                for suffix, part in (("", risk[:len(va)]), ("_masked_prior", risk[len(va):])):
                    key = label + suffix
                    predictions[key][va] = part
                    outer_rows.append({"configuration": name, "variant": key, "fold": fold,
                                       "penalty": penalty,
                                       "c_index": competition_score(outcomes.iloc[va], part,
                                                                    study_type.iloc[va])})
        for key, values in predictions.items():
            if not np.isfinite(values).all():
                raise ValueError(f"Incomplete predictions: {name}/{key}")
            oof[f"{name}_{key}"] = values
    return (pd.DataFrame(inner_rows), pd.DataFrame(outer_rows), pd.DataFrame(selected),
            pd.DataFrame(oof, index=features.index))
