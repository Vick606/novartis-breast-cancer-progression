"""Deterministic Day-99 patient features. No fitted transformations."""

import pandas as pd

from src.data import ID, TARGETS

BASE_COLUMNS = [
    "ETHNIC", "MENOSTAT", "AGEGROUP", "STAGEINIT", "STAGEBSL", "META", "LOC",
    *[f"METALOC{i}" for i in range(1, 7)],
    *[f"RECSTATUS{i}" for i in range(1, 4)],
    "HISTGRAD",
]
EXTENDED_COLUMNS = [
    "STAGEINITDAY", "AEACNRIB", "SAECOUNT", "CTCCOUNT", "MHCOUNT", "CMCOUNT",
    *[f"THERAPY{i}" for i in range(1, 6)],
]
SERIES = {
    "ECOG": ("ECOGDAY", ["ECOG"]),
    "VS": ("VSTESTDAY", ["WEIGHT", "HRTRATE", "DIABP", "SYSBP"]),
    "QS1": ("QSDAY", ["SCORE1", "SCORE2", "SCORE3"]),
    "QS2": ("QSDAY", ["SCORE4", "SCORE5"]),
    "ECG": ("ECGDAY", ["QTCFTIME", "QTINTERV", "EGHEARTRAT"]),
}


def summarize_series(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    """Collapse repeated days, then summarize observed values per patient."""
    day, cols = SERIES[name]
    if frame[day].gt(99).any():
        raise ValueError(f"{name}: post-landmark record")
    observed = frame.dropna(subset=[day]).copy()
    by_day = observed.groupby([ID, day], sort=True)[cols]
    # ECOG is ordinal. Use the worst recorded grade for conflicting same-day values.
    daily = (by_day.max() if name == "ECOG" else by_day.median()).reset_index()
    daily = daily.sort_values([ID, day])
    grouped = daily.groupby(ID, sort=False)
    out = pd.DataFrame(index=grouped.size().index)
    out[f"{name}_n_days"] = grouped.size()
    out[f"{name}_last_day"] = grouped[day].max()
    out[f"{name}_repeat_rows"] = observed.groupby(ID).size() - grouped.size()
    for col in cols:
        values = grouped[col]
        prefix = f"{name}_{col}"
        n = values.count()
        first, last = values.first(), values.last()
        out[f"{prefix}_n"] = n
        out[f"{prefix}_first"] = first
        out[f"{prefix}_last"] = last
        out[f"{prefix}_median"] = values.median()
        out[f"{prefix}_min"] = values.min()
        out[f"{prefix}_max"] = values.max()
        out[f"{prefix}_change"] = (last - first).where(n >= 2)
    return out


def summarize_history(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Summarize confirmed prior records and retain unknown responses."""
    pieces = []
    for name, start in [("PriorMED", "PTMEDSTARTDAY"), ("PriorRAD", "RADIOSTARTDAY"),
                        ("PriorSUR", "SURGERYDAY")]:
        frame = tables[name]
        if frame[start].gt(99).any():
            raise ValueError(f"{name}: post-landmark record")
        group = frame.groupby(ID)
        part = pd.DataFrame({f"{name}_n_records": group.size(),
                             f"{name}_latest_start": group[start].max()})
        if name == "PriorMED":
            known = group["PTMEDBRESP"].count()
            progressed = frame["PTMEDBRESP"].eq(4).groupby(frame[ID]).sum()
            part["PriorMED_n_known_response"] = known
            part["PriorMED_prior_progression_fraction"] = progressed / known.where(known > 0)
        if name == "PriorRAD":
            known = group["RADIOLOC"].count()
            brain = frame["RADIOLOC"].eq(3).groupby(frame[ID]).sum()
            part["PriorRAD_brain_fraction"] = brain / known.where(known > 0)
        if name == "PriorSUR":
            known = group["SURGERYRESIDIS"].count()  # Retains documented codes
            part["PriorSUR_n_coded_residual"] = known
        pieces.append(part)
    return pd.concat(pieces, axis=1)


def build_features(patients: pd.DataFrame, tables: dict[str, pd.DataFrame],
                   feature_set: str = "core") -> pd.DataFrame:
    """Return features indexed by ID in the original patient order."""
    if feature_set not in ("core", "extended"):
        raise ValueError("feature_set must be core or extended")
    if set(TARGETS) & set(patients):
        raise ValueError("Separate outcomes before building features")
    if not patients[ID].is_unique:
        raise ValueError("Patient IDs must be unique")
    columns = BASE_COLUMNS + (EXTENDED_COLUMNS if feature_set == "extended" else [])
    missing = set(columns) - set(patients)
    if missing:
        raise ValueError(f"Missing baseline columns: {sorted(missing)}")
    features = patients.set_index(ID)[columns].copy()
    series = ["ECOG", "VS", "QS1", "QS2"]
    if feature_set == "extended":
        series.append("ECG")
    for name in series:
        features = features.join(summarize_series(tables[name], name))
        features[f"{name}_n_days"] = features[f"{name}_n_days"].fillna(0)
        features[f"{name}_repeat_rows"] = features[f"{name}_repeat_rows"].fillna(0)
    if feature_set == "extended":
        history = summarize_history(tables)
        features = features.join(history)
        # No linked record means zero confirmed records. Other values stay unknown.
        for col in history:
            if col.endswith("_n_records"):
                features[col] = features[col].fillna(0)
    return features
