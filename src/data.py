"""Deterministic loading and schema checks for the competition data.

Learned transformations belong inside the validation folds.
"""

from pathlib import Path

import pandas as pd

ID = "USUBJID"
TARGETS = ("PROGRESS", "PROGRESSDAY")


def read_numeric_table(path: Path) -> pd.DataFrame:
    """Read encoded fields as numbers while preserving the patient ID."""
    frame = pd.read_csv(path, dtype={ID: "string"})
    if ID not in frame:
        raise ValueError(f"{path.name}: missing {ID}")
    if frame[ID].isna().any() or not frame[ID].str.fullmatch(r"[0-9a-f]{16}").all():
        raise ValueError(f"{path.name}: invalid patient identifiers")
    for col in frame.columns.difference([ID]):
        frame[col] = pd.to_numeric(frame[col], errors="raise")
    return frame


def load_split(data_dir: Path, split: str) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """Load one patient table and its linked tables without modifying source files."""
    if split not in ("train", "test"):
        raise ValueError("split must be train or test")
    patients = read_numeric_table(data_dir / f"{split}.csv")
    if not patients[ID].is_unique:
        raise ValueError(f"{split}: duplicate patient identifiers")
    tables = {}
    for path in sorted((data_dir / split).glob("*.csv")):
        frame = read_numeric_table(path)
        if not frame[ID].isin(patients[ID]).all():
            raise ValueError(f"{split}/{path.name}: orphan patient identifiers")
        tables[path.stem] = frame
    return patients, tables


def split_targets(patients: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate training outcomes from predictors, retaining IDs for alignment."""
    missing = set(TARGETS) - set(patients.columns)
    if missing:
        raise ValueError(f"Missing target columns: {sorted(missing)}")
    if not patients["PROGRESS"].isin([0, 1]).all():
        raise ValueError("PROGRESS must contain only 0 or 1")
    if not patients["PROGRESSDAY"].gt(99).all():
        raise ValueError("PROGRESSDAY must be greater than 99")
    return (
        patients.drop(columns=list(TARGETS)).copy(),
        patients[[ID, *TARGETS]].copy(),
    )
