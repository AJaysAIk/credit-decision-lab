import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

EXCLUDED = ["ID", "SEX", "EDUCATION", "MARRIAGE", "AGE", "default_next_month"]
FEATURES = ["LIMIT_BAL", "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"] + [
    f"{prefix}{i}" for prefix in ["BILL_AMT", "PAY_AMT"] for i in range(1, 7)
]


def load_public(root: Path):
    manifest = json.loads((root / "data/manifest.json").read_text())
    path = root / "data/public/uci_credit.csv.gz"
    if hashlib.sha256(path.read_bytes()).hexdigest() != manifest["snapshot_sha256"]:
        raise ValueError("Public snapshot checksum differs from the recorded source")
    frame = pd.read_csv(path)
    validate(frame)
    return frame


def validate(frame):
    required = set(FEATURES + EXCLUDED)
    if set(frame.columns) != required:
        raise ValueError("Unexpected schema")
    if frame.empty or not frame["ID"].is_unique:
        raise ValueError("IDs must be unique and data non-empty")
    if frame.isna().any().any() or not np.isfinite(frame.to_numpy(dtype=float)).all():
        raise ValueError("Missing or non-finite data")
    if not set(frame.default_next_month.unique()) <= {0, 1}:
        raise ValueError("Target must be binary")
    if (frame.LIMIT_BAL <= 0).any() or (frame.AGE < 18).any():
        raise ValueError("Invalid credit limit or age")
    for column in ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]:
        if not frame[column].between(-2, 9).all():
            raise ValueError("Invalid payment-status code")
    # Negative statement balances are retained: they can represent credit balances.


def public_split(frame, seed=20261130):
    """Identical model-input vectors cannot straddle partitions; ID is not a time field."""
    groups = pd.util.hash_pandas_object(frame[FEATURES], index=False).to_numpy()
    fold = np.full(len(frame), -1)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
    for number, (_, index) in enumerate(
        cv.split(frame[FEATURES], frame.default_next_month, groups)
    ):
        fold[index] = number
    splits = {
        "train": np.where(fold < 2)[0],
        "calibration": np.where(fold == 2)[0],
        "validation": np.where(fold == 3)[0],
        "test": np.where(fold == 4)[0],
    }
    for a, ia in splits.items():
        for b, ib in splits.items():
            if a != b and set(groups[ia]) & set(groups[ib]):
                raise AssertionError("Duplicate-feature leakage across splits")
    return splits, groups
