"""Fold-safe survival baselines and competition scoring."""

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from lifelines.utils import concordance_index
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data import ID

# Nominal codes, including documented unknown codes, are kept as categories.
BASELINE = [
    "MENOSTAT", "AGEGROUP", "STAGEINIT", "STAGEBSL", "META", "LOC",
    *[f"METALOC{i}" for i in range(1, 7)],
    *[f"RECSTATUS{i}" for i in range(1, 4)], "HISTGRAD",
]
LONGITUDINAL = [
    "ECOG_ECOG_last", "ECOG_ECOG_change", "VS_WEIGHT_last", "VS_WEIGHT_change",
    "QS1_SCORE1_last", "QS1_SCORE1_change", "QS1_SCORE2_last", "QS1_SCORE3_last",
    "QS2_SCORE4_last", "QS2_SCORE4_change", "QS2_SCORE5_last",
]
FEATURE_SETS = {"baseline": BASELINE, "longitudinal": BASELINE + LONGITUDINAL}
EXTENDED_COMPACT = [
    "SAECOUNT", "CTCCOUNT", "MHCOUNT", "CMCOUNT",
    "ECG_QTCFTIME_median", "PriorMED_n_records",
    "PriorMED_prior_progression_fraction", "PriorRAD_n_records", "PriorSUR_n_records",
]
REPEATED_FEATURE_SETS = {
    **FEATURE_SETS,
    "extended_compact": BASELINE + LONGITUDINAL + EXTENDED_COMPACT,
}


def competition_score(outcomes: pd.DataFrame, risk, study_type=None) -> float:
    """Mean Harrell C across available study strata, higher risk means earlier."""
    risk = np.asarray(risk, dtype=float)
    if len(risk) != len(outcomes) or not np.isfinite(risk).all():
        raise ValueError("Risk must be finite and aligned with outcomes")
    if study_type is None:
        strata = np.zeros(len(outcomes), dtype=int)
    else:
        strata = np.asarray(study_type)
        if len(strata) != len(outcomes) or pd.isna(strata).any():
            raise ValueError("Study types must be present and aligned")
    scores = []
    for stratum in np.unique(strata):
        mask = strata == stratum
        scores.append(concordance_index(
            outcomes["PROGRESSDAY"].to_numpy()[mask], -risk[mask],
            outcomes["PROGRESS"].to_numpy()[mask],
        ))
    return float(np.mean(scores))


def make_folds(outcomes: pd.DataFrame, seed: int = 42):
    """Create fixed patient-level folds, stratified by observed event status."""
    splitter = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    return list(splitter.split(outcomes, outcomes["PROGRESS"]))


def prepare_fold(train: pd.DataFrame, valid: pd.DataFrame, columns: list[str],
                 category_policy: str = "legacy"):
    """Fit encoding, imputation, scaling and constant removal on training only."""
    categorical = [c for c in columns if c in BASELINE]
    numeric = [c for c in columns if c not in categorical]
    a, b = train[columns].copy(), valid[columns].copy()
    for frame in (a, b):
        for col in categorical:
            frame[col] = frame[col].astype("string").fillna("__missing__").astype(object)
    if category_policy not in ("legacy", "full"):
        raise ValueError("Unknown category policy")
    transformers = []
    if categorical:
        transformers.append(("cat", OneHotEncoder(
            handle_unknown="ignore", drop="first" if category_policy == "legacy" else None,
            sparse_output=False
        ), categorical))
    if numeric:
        transformers.append(("num", make_pipeline(
            SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True),
            StandardScaler(),
        ), numeric))
    transform = ColumnTransformer(transformers, sparse_threshold=0)
    x_train = transform.fit_transform(a)
    x_valid = transform.transform(b)
    variance = VarianceThreshold()
    return variance.fit_transform(x_train), variance.transform(x_valid)


def fit_predict(model_name, x_train, x_valid, outcomes, seed=42):
    """Return log-risk scores for held-out patients."""
    duration = outcomes["PROGRESSDAY"].to_numpy(dtype=float) - 99
    event = outcomes["PROGRESS"].to_numpy(dtype=int)
    if (duration <= 0).any():
        raise ValueError("All patients must be at risk at Day 99")
    if model_name == "cox":
        names = [f"x{i}" for i in range(x_train.shape[1])]
        frame = pd.DataFrame(x_train, columns=names)
        frame["duration"] = duration
        frame["event"] = event
        model = CoxPHFitter(penalizer=0.1)
        model.fit(frame, duration_col="duration", event_col="event")
        return model.predict_log_partial_hazard(pd.DataFrame(x_valid, columns=names)).to_numpy()
    if model_name == "catboost":
        # CatBoost Cox uses positive event times and negative censored times.
        # Imported lazily so non-CatBoost work does not require the package.
        from catboost import CatBoostRegressor
        signed_time = np.where(event == 1, duration, -duration)
        model = CatBoostRegressor(
            loss_function="Cox", iterations=500, depth=4, learning_rate=0.03,
            l2_leaf_reg=5, random_seed=seed, thread_count=4,
            verbose=False, allow_writing_files=False,
        )
        model.fit(x_train, signed_time)
        return np.asarray(model.predict(x_valid, prediction_type="RawFormulaVal"))
    raise ValueError(f"Unknown model: {model_name}")


def evaluate(features, outcomes, study_type, folds, model_name, columns, seed=42,
             category_policy="legacy"):
    """Evaluate one configuration using the supplied patient folds."""
    if not features.index.equals(outcomes.index) or not features.index.equals(study_type.index):
        raise ValueError("Patient alignment mismatch")
    oof = np.full(len(features), np.nan)
    results = []
    for fold, (tr, va) in enumerate(folds, 1):
        x_tr, x_va = prepare_fold(features.iloc[tr], features.iloc[va], columns, category_policy)
        risk = fit_predict(model_name, x_tr, x_va, outcomes.iloc[tr], seed)
        if np.isfinite(oof[va]).any():
            raise ValueError("Validation folds overlap")
        oof[va] = risk
        score = competition_score(outcomes.iloc[va], risk, study_type.iloc[va])
        results.append({"fold": fold, "c_index": score, "encoded_features": x_tr.shape[1]})
    if not np.isfinite(oof).all():
        raise ValueError("Incomplete out-of-fold predictions")
    return pd.DataFrame(results), pd.Series(oof, index=features.index, name="risk")
