"""Compare independently rerun numerical evidence; plots/PDF metadata are not byte checks."""

import json
import sys
from pathlib import Path

import numpy as np


def verify(reference, candidate):
    a = json.loads((reference / "summary.json").read_text())
    b = json.loads((candidate / "summary.json").read_text())
    x, y = a["public_credit_benchmark"], b["public_credit_benchmark"]
    assert x["selected"] == y["selected"]
    assert x["partitions"] == y["partitions"]
    comparisons = []
    for name in x["test_metrics"]:
        for metric in ["roc_auc", "average_precision", "brier", "log_loss"]:
            left, right = x["test_metrics"][name][metric], y["test_metrics"][name][metric]
            tolerance = 0.001 if metric in ["roc_auc", "average_precision"] else 0.0001
            assert abs(left - right) <= tolerance, (name, metric, left, right)
            comparisons.append(
                {
                    "track": "public",
                    "model": name,
                    "metric": metric,
                    "reference": left,
                    "rerun": right,
                    "absolute_tolerance": tolerance,
                }
            )
    x, y = a["synthetic_lending_case"], b["synthetic_lending_case"]
    assert x["selected_policy"] == y["selected_policy"]
    for name in ["selected_test", "baseline_test"]:
        for metric in ["approved", "booked"]:
            assert x[name][metric] == y[name][metric]
        for metric in ["expected_npv", "realised_npv"]:
            assert np.isclose(x[name][metric], y[name][metric], atol=0.02, rtol=0)
    assert a["synthetic_fraud_case"] == b["synthetic_fraud_case"]
    assert b["sql_checks"]["data_integrity"][0] == {
        "duplicate_ids": 0,
        "impossible_bookings": 0,
        "invalid_pd": 0,
    }
    return {
        "status": "passed",
        "public_metric_comparisons": comparisons,
        "synthetic_policy_and_booking_counts": "matched",
        "synthetic_npv_absolute_tolerance_gbp": 0.02,
        "fraud_confusion_counts": "matched",
        "scope": ("fixed data/dependencies/seeds; not a different population or training split"),
    }


if __name__ == "__main__":
    result = verify(Path(sys.argv[1]), Path(sys.argv[2]))
    (Path(sys.argv[2]) / "reproduction_verification.json").write_text(json.dumps(result, indent=2))
    print(
        json.dumps(
            {
                "status": result["status"],
                "public_comparisons": len(result["public_metric_comparisons"]),
                "synthetic_policy": result["synthetic_policy_and_booking_counts"],
            }
        )
    )
