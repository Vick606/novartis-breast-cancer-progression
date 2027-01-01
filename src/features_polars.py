"""Polars candidate for deterministic features. Verify against src.features."""

from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import theilslopes

from src.data import ID, TARGETS
from src.features import BASE_COLUMNS, EXTENDED_COLUMNS, SERIES


def read_numeric_table(path: Path) -> pl.DataFrame:
    frame = pl.read_csv(path, schema_overrides={ID: pl.String}, infer_schema_length=10000)
    if ID not in frame.columns:
        raise ValueError(f"{path.name}: missing {ID}")
    if frame.select((~pl.col(ID).str.contains(r"^[0-9a-f]{16}$")).fill_null(True).any()).item():
        raise ValueError(f"{path.name}: invalid patient IDs")
    return frame.with_columns(pl.all().exclude(ID).cast(pl.Float64, strict=True))


def load_split(data_dir: Path, split: str):
    if split not in ("train", "test"):
        raise ValueError("split must be train or test")
    patients = read_numeric_table(data_dir / f"{split}.csv")
    if patients[ID].n_unique() != patients.height:
        raise ValueError(f"{split}: duplicate patient IDs")
    tables = {}
    ids = set(patients[ID].to_list())
    for path in sorted((data_dir / split).glob("*.csv")):
        frame = read_numeric_table(path)
        if not set(frame[ID].to_list()).issubset(ids):
            raise ValueError(f"{split}/{path.name}: orphan patient IDs")
        tables[path.stem] = frame
    return patients, tables


def summarize_series(frame: pl.DataFrame, name: str) -> pl.DataFrame:
    day, cols = SERIES[name]
    if frame.select((pl.col(day) > 99).fill_null(False).any()).item():
        raise ValueError(f"{name}: post-landmark record")
    agg = [
        (pl.col(c).max() if name == "ECOG" else pl.col(c).median()).alias(c)
        for c in cols
    ]
    daily = (
        frame.drop_nulls(subset=[day])
        .group_by([ID, day]).agg(*agg, pl.len().alias("_rows"))
        .sort([ID, day])
    )
    summaries = [
        pl.len().alias(f"{name}_n_days"),
        pl.col(day).max().alias(f"{name}_last_day"),
        (pl.col("_rows").sum() - pl.len()).alias(f"{name}_repeat_rows"),
    ]
    for col in cols:
        v = pl.col(col)
        first, last = v.drop_nulls().first(), v.drop_nulls().last()
        prefix = f"{name}_{col}"
        summaries.extend([
            v.count().alias(f"{prefix}_n"),
            first.alias(f"{prefix}_first"),
            last.alias(f"{prefix}_last"),
            v.median().alias(f"{prefix}_median"),
            v.min().alias(f"{prefix}_min"),
            v.max().alias(f"{prefix}_max"),
            pl.when(v.count() >= 2).then(last - first).otherwise(None)
            .alias(f"{prefix}_change"),
        ])
    return daily.group_by(ID).agg(summaries)


def summarize_history(tables: dict[str, pl.DataFrame]) -> list[tuple[str, pl.DataFrame]]:
    pieces = []
    for name, start in [("PriorMED", "PTMEDSTARTDAY"), ("PriorRAD", "RADIOSTARTDAY"),
                        ("PriorSUR", "SURGERYDAY")]:
        frame = tables[name]
        if frame.select((pl.col(start) > 99).fill_null(False).any()).item():
            raise ValueError(f"{name}: post-landmark record")
        exprs = [pl.len().alias(f"{name}_n_records"),
                 pl.col(start).max().alias(f"{name}_latest_start")]
        if name == "PriorMED":
            known = pl.col("PTMEDBRESP").count()
            exprs.extend([
                known.alias("PriorMED_n_known_response"),
                pl.when(known > 0).then((pl.col("PTMEDBRESP") == 4).sum() / known)
                .otherwise(None).alias("PriorMED_prior_progression_fraction"),
            ])
        if name == "PriorRAD":
            known = pl.col("RADIOLOC").count()
            exprs.append(
                pl.when(known > 0).then((pl.col("RADIOLOC") == 3).sum() / known)
                .otherwise(None).alias("PriorRAD_brain_fraction")
            )
        if name == "PriorSUR":
            exprs.append(pl.col("SURGERYRESIDIS").count().alias("PriorSUR_n_coded_residual"))
        pieces.append((name, frame.group_by(ID).agg(exprs)))
    return pieces


def build_trend_features(tables: dict[str, pl.DataFrame]) -> pl.DataFrame:
    """Robust elapsed-time slopes for repeated landmark-period measurements.

    ECOG same-day readings use the worst grade; vital-sign same-day readings
    use the median. A slope is emitted only for at least three distinct observed
    days. Slopes are units per 100 elapsed days; visit counts and schedules are
    not used.
    """
    trend_columns = [
        "trend_ecog_ecog_slope100",
        "trend_vs_weight_slope100",
        "trend_vs_hrtrate_slope100",
        "trend_vs_diabp_slope100",
        "trend_vs_sysbp_slope100",
    ]
    rows = []
    patient_values = {}
    specs = [
        ("ECOG", "ECOGDAY", ["ECOG"], "ecog", max),
        ("VS", "VSTESTDAY", ["WEIGHT", "HRTRATE", "DIABP", "SYSBP"], "vs", np.nanmedian),
    ]
    for name, day_col, value_columns, prefix, collapse in specs:
        frame = tables[name]
        if frame.select((pl.col(day_col) > 99).fill_null(False).any()).item():
            raise ValueError(f"{name}: post-landmark record")
        records = (
            frame.select([ID, day_col, *value_columns])
            .drop_nulls(subset=[day_col])
            .to_dict(as_series=False)
        )
        by_patient_day = {}
        for i, patient_id in enumerate(records[ID]):
            day = records[day_col][i]
            if day is None or not np.isfinite(float(day)):
                continue
            key = (patient_id, int(day))
            bucket = by_patient_day.setdefault(key, {})
            for column in value_columns:
                value = records[column][i]
                if value is not None and np.isfinite(float(value)):
                    bucket.setdefault(column, []).append(float(value))

        grouped = {}
        for (patient_id, day), bucket in by_patient_day.items():
            grouped.setdefault(patient_id, {})
            for column, values in bucket.items():
                grouped[patient_id].setdefault(column, []).append(
                    (day, collapse(values))
                )

        for patient_id, columns in grouped.items():
            out = patient_values.setdefault(patient_id, {ID: patient_id})
            for column, points in columns.items():
                points = sorted(set((day, float(value)) for day, value in points))
                unique_days = sorted({day for day, _ in points})
                if len(unique_days) >= 3:
                    by_day = {}
                    for day, value in points:
                        by_day.setdefault(day, []).append(value)
                    day_values = [(day, collapse(values)) for day, values in by_day.items()]
                    day_values.sort()
                    days = np.asarray([p[0] for p in day_values], dtype=float)
                    values = np.asarray([p[1] for p in day_values], dtype=float)
                    if len(days) >= 3 and np.unique(days).size >= 3 and np.ptp(days) > 0:
                        slope = float(theilslopes(values, days / 100.0).slope)
                        if np.isfinite(slope):
                            output_name = (
                                f"trend_{prefix}_{column.lower()}_slope100"
                            )
                            out[output_name] = slope

    for patient_id, out in patient_values.items():
        rows.append({column: out.get(column) for column in [ID, *trend_columns]})
    return pl.DataFrame(rows, schema={
        ID: pl.String,
        **{column: pl.Float64 for column in trend_columns},
    })


def build_features(patients: pl.DataFrame, tables: dict[str, pl.DataFrame],
                   feature_set: str = "core") -> pl.DataFrame:
    if feature_set not in ("core", "extended"):
        raise ValueError("feature_set must be core or extended")
    if set(TARGETS) & set(patients.columns):
        raise ValueError("Separate outcomes before building features")
    if patients[ID].n_unique() != patients.height:
        raise ValueError("Patient IDs must be unique")
    cols = BASE_COLUMNS + (EXTENDED_COLUMNS if feature_set == "extended" else [])
    features = patients.select([ID, *cols])
    series = ["ECOG", "VS", "QS1", "QS2"] + (["ECG"] if feature_set == "extended" else [])
    for name in series:
        features = features.join(summarize_series(tables[name], name), on=ID,
                                 how="left", maintain_order="left")
        features = features.with_columns(
            pl.col(f"{name}_n_days", f"{name}_repeat_rows").fill_null(0)
        )
    if feature_set == "extended":
        for name, part in summarize_history(tables):
            features = features.join(part, on=ID, how="left", maintain_order="left")
            features = features.with_columns(pl.col(f"{name}_n_records").fill_null(0))
    return features
