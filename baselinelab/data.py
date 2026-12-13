"""Loading and cleaning CICIoT2023 CSV files."""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

from .labels import SCHEMES, unknown_labels

LABEL_CANDIDATES = ("label", "Label", "class", "Class")


def find_csvs(data_dir: str) -> list[str]:
    files = sorted(glob.glob(os.path.join(data_dir, "**", "*.csv"), recursive=True))
    if not files:
        raise FileNotFoundError(
            f"No CSV files found under {data_dir}. Run scripts/download.py first, "
            "or copy the CICIoT2023 CSV files into that folder."
        )
    return files


def _label_column(columns) -> str:
    for c in LABEL_CANDIDATES:
        if c in columns:
            return c
    raise ValueError(f"Could not find a label column. Columns seen: {list(columns)[:10]}...")


def load(data_dir: str, sample_frac: float = 0.05, max_files: int | None = None,
         seed: int = 42, chunksize: int = 500_000, verbose: bool = True) -> pd.DataFrame:
    """Read the CSV files and keep a random fraction of rows from each one.

    The full dataset is tens of millions of rows. Sampling per file keeps
    memory low and keeps the class mix close to the original.
    """
    files = find_csvs(data_dir)
    if max_files:
        files = files[:max_files]
    rng = np.random.default_rng(seed)
    parts = []
    for i, path in enumerate(files, 1):
        for chunk in pd.read_csv(path, chunksize=chunksize, low_memory=False):
            if sample_frac < 1.0:
                mask = rng.random(len(chunk)) < sample_frac
                chunk = chunk.loc[mask]
            parts.append(chunk)
        if verbose:
            print(f"  read {i}/{len(files)}: {os.path.basename(path)}")
    df = pd.concat(parts, ignore_index=True)
    label_col = _label_column(df.columns)
    if label_col != "label":
        df = df.rename(columns={label_col: "label"})
    df["label"] = df["label"].astype(str).str.strip()
    return df


def clean(df: pd.DataFrame, drop_duplicates: bool = True, verbose: bool = True):
    """Clean the features and return (X, raw_labels, report).

    Steps: keep numeric columns, turn +/-inf into NaN, drop rows with NaN,
    optionally drop exact duplicate rows, drop columns that never change.
    """
    report = {"rows_in": len(df)}
    y = df["label"]
    X = df.drop(columns=["label"]).apply(pd.to_numeric, errors="coerce")
    X = X.replace([np.inf, -np.inf], np.nan)
    keep = X.notna().all(axis=1)
    report["rows_with_nan_or_inf"] = int((~keep).sum())
    X, y = X.loc[keep], y.loc[keep]
    if drop_duplicates:
        dup = pd.concat([X, y], axis=1).duplicated()
        report["duplicate_rows"] = int(dup.sum())
        X, y = X.loc[~dup], y.loc[~dup]
    constant = [c for c in X.columns if X[c].nunique(dropna=False) <= 1]
    X = X.drop(columns=constant)
    report["constant_columns_dropped"] = constant
    report["rows_out"] = len(X)
    report["features"] = X.shape[1]
    report["unknown_labels"] = unknown_labels(y.unique())
    X = X.astype(np.float32)
    if verbose:
        print(f"  cleaning: {report['rows_in']:,} rows in, {report['rows_out']:,} rows out, "
              f"{report['features']} features")
        if report["unknown_labels"]:
            print(f"  note: labels not in the official list: {report['unknown_labels']}")
    return X.reset_index(drop=True), y.reset_index(drop=True), report


def make_target(raw_labels: pd.Series, scheme: str) -> pd.Series:
    return raw_labels.map(SCHEMES[scheme])


def cap_per_class(X, y, max_per_class: int | None, seed: int = 42):
    """Limit each class to max_per_class rows (training set only)."""
    if not max_per_class:
        return X, y
    idx = (
        y.groupby(y, group_keys=False)
        .apply(lambda s: s.sample(min(len(s), max_per_class), random_state=seed))
        .index
    )
    return X.loc[idx], y.loc[idx]
