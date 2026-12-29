"""Polars candidate for deterministic features. Verify against src.features."""

from pathlib import Path

import polars as pl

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
