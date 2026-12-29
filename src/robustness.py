"""Cox feature ablations and inference-time missing-feature stress tests."""

import numpy as np
import pandas as pd

from src.modeling import (
    EXTENDED_COMPACT,
    FEATURE_SETS,
    competition_score,
    evaluate,
    fit_predict,
    prepare_fold,
)

GROUPS = {
    "safety_history_counts": ["SAECOUNT", "CTCCOUNT", "MHCOUNT", "CMCOUNT"],
    "ecg": ["ECG_QTCFTIME_median"],
    "prior_treatment": [
        "PriorMED_n_records", "PriorMED_prior_progression_fraction",
        "PriorRAD_n_records", "PriorSUR_n_records",
    ],
}
FULL = FEATURE_SETS["longitudinal"] + EXTENDED_COMPACT


def evaluate_robustness(features, outcomes, study_type, folds):
    """Evaluate retrained ablations and masked validation data on the same folds."""
    if not features.index.equals(outcomes.index) or not features.index.equals(study_type.index):
        raise ValueError("Patient alignment mismatch")
    results = []
    risks = {}
    for name, columns in {
        "longitudinal": FEATURE_SETS["longitudinal"],
        **{f"without_{group}": [c for c in FULL if c not in removed]
           for group, removed in GROUPS.items()},
    }.items():
        scores, oof = evaluate(features, outcomes, study_type, folds, "cox", columns,
                               category_policy="full")
        results.append(scores.assign(configuration=name))
        risks[name] = oof

    # Fit on complete training folds, then mask only the held-out patients.
    masks = {"full": [], **{f"masked_{g}": cols for g, cols in GROUPS.items()},
             "masked_all_extended": EXTENDED_COMPACT}
    masked_oof = {name: np.full(len(features), np.nan) for name in masks}
    for fold, (tr, va) in enumerate(folds, 1):
        train, valid = features.iloc[tr], features.iloc[va]
        variants = []
        for columns in masks.values():
            variant = valid[FULL].astype(float).copy()
            variant.loc[:, columns] = np.nan
            variants.append(variant)
        combined = pd.concat(variants, ignore_index=True)
        x_tr, x_va = prepare_fold(train, combined, FULL, category_policy="full")
        risk = fit_predict("cox", x_tr, x_va, outcomes.iloc[tr])
        for i, name in enumerate(masks):
            part = risk[i * len(va):(i + 1) * len(va)]
            masked_oof[name][va] = part
            score = competition_score(outcomes.iloc[va], part, study_type.iloc[va])
            results.append(pd.DataFrame([{"fold": fold, "c_index": score,
                                          "encoded_features": x_tr.shape[1],
                                          "configuration": name}]))
    for name, risk in masked_oof.items():
        if not np.isfinite(risk).all():
            raise ValueError(f"Incomplete predictions for {name}")
        risks[name] = pd.Series(risk, index=features.index)
    return pd.concat(results, ignore_index=True), pd.DataFrame(risks)
