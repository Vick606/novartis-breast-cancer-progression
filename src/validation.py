"""Transfer-robust validation helpers for Phase 16.

Adapted from prvsiyan's section 8 (docs/community_evidence.md): folds are
stratified on event and follow-up-time quartile; each fold additionally reports
a stress score (complete-record patients after protocol-like visit counts and
fuller event lists) and a pseudo-trial score (patients who would pass typical
trial entry rules). The stress and pseudo-trial scores imitate the trial
cohort; they cannot measure it.
"""

import numpy as np
import pandas as pd

N_DAY_COLUMNS = {"VS": "VS_n_days", "ECOG": "ECOG_n_days", "ECG": "ECG_n_days",
                 "QS1": "QS1_n_days"}
TOTALS = ["SAECOUNT", "CTCCOUNT", "MHCOUNT", "CMCOUNT"]


def make_stratified_folds(T, E, k=5, seed=0):
    """k folds stratified on event status and follow-up-time quartile
    (layer = 4 * event + time quartile), reshuffled per seed."""
    T = np.asarray(T, dtype=float)
    E = np.asarray(E, dtype=int)
    layer = 4 * E + np.digitize(T, np.quantile(T, [.25, .5, .75]))
    rng = np.random.default_rng(seed)
    part = np.zeros(len(T), dtype=int)
    for s in np.unique(layer):
        rows = rng.permutation(np.flatnonzero(layer == s))
        part[rows] = (np.arange(len(rows)) + rng.integers(k)) % k
    return [(np.flatnonzero(part != f), np.flatnonzero(part == f))
            for f in range(k)]


def complete_records(features):
    """Patients with at least one recorded day in VS, ECOG, ECG and QS1."""
    cols = [c for c in N_DAY_COLUMNS.values() if c in features.columns]
    if not cols:
        raise ValueError("No visit-count columns found for complete records")
    return np.logical_and.reduce([features[c].to_numpy() > 0 for c in cols])


def would_enter_a_trial(features):
    """Typical entry rules: baseline ECOG <= 1 or unrecorded, receptor 1 not
    positive, and no chemotherapy in the advanced setting (prvsiyan)."""
    unfit = features["ECOG_ECOG_first"] > 1
    if "RECSTATUS1" in features.columns:
        unfit = unfit | (features["RECSTATUS1"] == 1)
    if {"m_ch_n", "m_set3"} <= set(features.columns):
        unfit = unfit | ((features["m_ch_n"] > 0) & (features["m_set3"] > 0))
    return (~unfit.fillna(False)).to_numpy()


def trial_shift(valid, fitted, seed=0):
    """What a protocol does to the tables: every patient receives the training
    90th-percentile visit counts, and event/history/medication totals gain
    Poisson noise at the training mean (prvsiyan's trial_shift)."""
    rng = np.random.default_rng(seed)
    X = valid.copy()
    visits = [c for c in N_DAY_COLUMNS.values() if c in X.columns]
    if visits:
        X[visits] = np.nanquantile(fitted[visits].to_numpy(), .9, axis=0)
    for c in TOTALS:
        if c in X.columns:
            X[c] = X[c] + rng.poisson(max(float(np.nanmean(fitted[c].to_numpy())), .5),
                                      len(X))
    return X
