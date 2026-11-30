from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from creditlab.data import EXCLUDED, FEATURES, load_public, public_split, validate
from creditlab.modelling import calibration_table, evaluate_candidates

ROOT = Path(__file__).resolve().parents[1]


def test_public_snapshot_checksum_schema_and_target():
    frame = load_public(ROOT)
    assert len(frame) == 30000 and frame.default_next_month.sum() == 6636
    assert not set(FEATURES) & set(EXCLUDED)
    assert (frame.BILL_AMT1 < 0).any()  # Legitimate negative statement balances are retained.


def test_tampered_snapshot_is_rejected_before_parsing(tmp_path):
    (tmp_path / "data/public").mkdir(parents=True)
    (tmp_path / "data/manifest.json").write_text((ROOT / "data/manifest.json").read_text())
    (tmp_path / "data/public/uci_credit.csv.gz").write_bytes(b"not the public snapshot")
    with pytest.raises(ValueError, match="checksum"):
        load_public(tmp_path)


@pytest.mark.parametrize("mutation", ["id", "nan", "target", "status", "column"])
def test_data_quality_guardrails(mutation):
    d = load_public(ROOT).head(20).copy()
    if mutation == "id":
        d.loc[1, "ID"] = d.loc[0, "ID"]
    if mutation == "nan":
        d.loc[1, "LIMIT_BAL"] = np.nan
    if mutation == "target":
        d.loc[1, "default_next_month"] = 7
    if mutation == "status":
        d.loc[1, "PAY_0"] = 20
    if mutation == "column":
        d["unexpected"] = 0
    with pytest.raises(ValueError):
        validate(d)


def test_duplicate_feature_vectors_cannot_cross_partitions():
    d = load_public(ROOT).head(400).copy()
    duplicate = d.head(20).copy()
    duplicate["ID"] += 100000
    d = pd.concat([d, duplicate], ignore_index=True)
    split, groups = public_split(d)
    assert sum(map(len, split.values())) == len(d)
    for name, ix in split.items():
        for other, iy in split.items():
            if name != other:
                assert not set(groups[ix]) & set(groups[iy])
    again, _ = public_split(d)
    assert all(np.array_equal(split[k], again[k]) for k in split)


def test_test_labels_do_not_change_fitted_predictions_or_model_selection():
    rng = np.random.default_rng(21)
    x = pd.DataFrame(rng.normal(size=(300, 4)))
    y = (x[0].to_numpy() + rng.normal(size=300) > 0.1).astype(int)
    split = {
        "train": np.arange(120),
        "calibration": np.arange(120, 180),
        "validation": np.arange(180, 240),
        "test": np.arange(240, 300),
    }
    first, pred, _, _ = evaluate_candidates(x, y, split)
    changed = y.copy()
    changed[240:] = 1 - changed[240:]
    second, newpred, _, _ = evaluate_candidates(x, changed, split)
    assert first == second
    assert all(np.allclose(pred[k]["test"], newpred[k]["test"]) for k in pred)


def test_calibration_bins_preserve_all_observations():
    table = calibration_table([0, 1, 1, 0], [0, 0.1, 0.9, 1])
    assert table["count"].sum() == 4
