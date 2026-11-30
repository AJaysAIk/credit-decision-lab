import hashlib
import json
import platform
import sqlite3
from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from .data import FEATURES, load_public, public_split
from .economics import Assumptions, break_even_pd
from .modelling import calibration_table, evaluate_candidates, metrics, paired_interval
from .simulation import (
    Policy,
    choose_policy,
    cohort,
    fraud_case,
    origination_model,
    paired_policy_interval,
    policy_values,
)


def json_write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def psi(reference, current, bins=10):
    reference, current = np.asarray(reference), np.asarray(current)
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)))
    if len(edges) < 2:
        edges = np.array([reference[0] - 0.5, reference[0] + 0.5])
    edges[0], edges[-1] = -np.inf, np.inf
    a = np.histogram(reference, edges)[0] / len(reference)
    b = np.histogram(current, edges)[0] / len(current)
    a, b = np.maximum(a, 1e-6), np.maximum(b, 1e-6)
    a, b = a / a.sum(), b / b.sum()
    return float(np.sum((b - a) * np.log(b / a)))


def public_experiment(root, out):
    data = load_public(root)
    split, groups = public_split(data)
    target = data.default_next_month.to_numpy()
    selected, predictions, validation, test = evaluate_candidates(data[FEATURES], target, split)
    selection = {
        "selected_by": "validation log loss, tie-broken by model name",
        "selected": selected,
        "validation_metrics": validation,
        "test_metrics": test,
        "target_horizon": "next-month default payment, not lifetime or annual PD",
        "test_reused_for_selection": False,
        "excluded_predictors": ["ID", "SEX", "EDUCATION", "MARRIAGE", "AGE"],
        "features": FEATURES,
        "grouping": "identical model-input vectors, target ignored",
        "partitions": {
            name: {
                "rows": len(ix),
                "positive_rate": float(target[ix].mean()),
                "id_sha256": hashlib.sha256(data.ID.iloc[ix].to_numpy().tobytes()).hexdigest(),
            }
            for name, ix in split.items()
        },
        "total_rows": len(data),
        "unique_feature_groups": len(np.unique(groups)),
        "bootstrap_vs_prior": paired_interval(
            target[split["test"]], predictions[selected]["test"], predictions["prior"]["test"]
        ),
    }
    from .statistics import default_association

    test_ix = split["test"]
    selection["exploratory_association"] = default_association(
        target[test_ix], data.PAY_0.iloc[test_ix].to_numpy() >= 2
    )
    profile = data[FEATURES].describe(percentiles=[0.25, 0.5, 0.75]).T
    profile["iqr"] = profile["75%"] - profile["25%"]
    profile.to_csv(out / "public_data_profile.csv")
    assignment = pd.DataFrame({"id": data.ID, "group": groups.astype(str)})
    assignment["partition"] = ""
    for name, ix in split.items():
        assignment.loc[ix, "partition"] = name
    assignment.to_csv(
        out / "public_split_manifest.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    ix = split["test"]
    scored = data.iloc[ix][["ID", "SEX", "AGE", "LIMIT_BAL", "default_next_month"]].copy()
    scored["predicted_pd_next_month"] = predictions[selected]["test"]
    scored["risk_band"] = pd.cut(
        scored.predicted_pd_next_month, [0, 0.1, 0.2, 0.4, 1], include_lowest=True
    ).astype(str)
    scored.to_csv(
        out / "public_test_predictions.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    calibration_table(target[ix], predictions[selected]["test"]).to_csv(
        out / "calibration.csv", index=False
    )
    audit = []
    for name, frame in scored.groupby("SEX"):
        row = {
            "audit_group": f"source_SEX_code_{name}",
            "n": len(frame),
            "observed_rate": float(frame.default_next_month.mean()),
            "predicted_rate": float(frame.predicted_pd_next_month.mean()),
        }
        row["brier"] = float(
            np.mean((frame.default_next_month - frame.predicted_pd_next_month) ** 2)
        )
        audit.append(row)
    selection["group_audit"] = audit
    selection["audit_limit"] = (
        "Demographic exclusion does not remove proxies or establish fairness."
    )
    json_write(out / "public_model.json", selection)
    return selection, scored


def synthetic_experiment(out):
    train, calibration = cohort(10000, 100), cohort(4000, 200)
    validation, test = cohort(4000, 300), cohort(6000, 400)
    predict = origination_model(train, calibration)
    val_pd, test_pd = predict(validation), predict(test)
    selected, grid = choose_policy(validation, val_pd)
    grid.to_csv(out / "policy_grid.csv", index=False)
    # Fixed risk-aware reference; retain a separate naive approve-all comparator.
    baseline = Policy(0.24, 5000, 0.15, 20)
    naive_policy = Policy(0.24, 5000, 1.0, -1e9)
    chosen, candidate_values, approved, booked = policy_values(test, test_pd, selected)
    reference, reference_values, *_ = policy_values(test, test_pd, baseline)
    naive, *_ = policy_values(test, test_pd, naive_policy)
    results = {
        "selected_policy": asdict(selected),
        "baseline_policy": asdict(baseline),
        "selection_partition": "synthetic validation seed 300; maximise model-expected NPV",
        "grid_candidates": len(grid),
        "test_applicants": len(test),
        "training_sizes": {"train": 10000, "calibration": 4000, "validation": 4000, "test": 6000},
        "synthetic_model_test": metrics(test.default_12m, test_pd),
        "selected_test": chosen,
        "baseline_test": reference,
        "naive_reference_test": naive,
        "paired_gain_interval": paired_policy_interval(candidate_values, reference_values),
        "assumptions": asdict(Assumptions()),
        "price_and_limit_response": (
            "Assumed sigmoid take-up; not estimated from UCI or UK customers"
        ),
        "currency": "illustrative GBP; no Taiwan-dollar conversion",
        "boundary_solution": selected.nominal_annual_rate == 0.36,
        "stress": [],
    }
    stress_specs = [
        ("base", 1.0, 0.20, 0.08, 0.24),
        ("higher_defaults", 1.5, 0.20, 0.08, 0.24),
        ("recession_assumption", 2.0, 0.10, 0.12, 0.24),
        ("cheaper_competitor", 1.0, 0.20, 0.08, 0.18),
    ]
    for name, multiplier, recovery, discount, competition in stress_specs:
        a = replace(Assumptions(), recovery_rate=recovery, annual_discount=discount)
        adaptive, *_ = policy_values(test, test_pd, selected, a, multiplier, competition)
        # A frozen approval-book counterfactual isolates portfolio sensitivity: stop
        # re-underwriting here. Compare the same original bookings after stress.
        from .economics import default_months, realised_npv

        principal = np.minimum.reduce(
            [
                test.requested.to_numpy(),
                np.full(len(test), selected.principal_cap),
                0.15 * test.income.to_numpy(),
            ]
        )
        stressed_pd = 1 - (1 - test.true_pd12.to_numpy()) ** multiplier
        months = default_months(stressed_pd, test.default_u.to_numpy())
        frozen = np.where(
            booked, realised_npv(principal, selected.nominal_annual_rate, months, a), 0
        )
        results["stress"].append(
            {
                "scenario": name,
                "hazard_multiplier": multiplier,
                "recovery_rate": recovery,
                "annual_discount": discount,
                "competitor_nominal_rate": competition,
                "new_business_reunderwritten_npv": adaptive["realised_npv"],
                "new_business_approval_rate": adaptive["approval_rate"],
                "frozen_original_book_npv": float(frozen.sum()),
                "scope": "assumed scenario, not an empirical macroeconomic forecast",
            }
        )
    break_even = [
        {
            "principal": 3000,
            "nominal_annual_rate": rate,
            "break_even_annual_pd": break_even_pd(3000, rate),
        }
        for rate in [0.0, 0.12, 0.18, 0.24, 0.30, 0.36]
    ]
    pd.DataFrame(break_even).to_csv(out / "break_even.csv", index=False)
    results["break_even_pd"] = break_even
    heatmap = []
    for multiplier in [1.0, 1.5, 2.0, 2.5]:
        for discount in [0.04, 0.08, 0.12, 0.16]:
            a = replace(Assumptions(), annual_discount=discount)
            summary, *_ = policy_values(test, test_pd, selected, a, multiplier)
            heatmap.append(
                {
                    "hazard_multiplier": multiplier,
                    "annual_discount": discount,
                    "npv_per_applicant": summary["npv_per_applicant"],
                }
            )
    pd.DataFrame(heatmap).to_csv(out / "sensitivity.csv", index=False)
    shifted = test.copy()
    shifted["risk_score"] = (shifted.risk_score + 0.15).clip(0, 1)
    results["drift_injection"] = {
        "risk_score_psi": psi(test.risk_score, shifted.risk_score),
        "mean_prediction_before": float(test_pd.mean()),
        "mean_prediction_after": float(predict(shifted).mean()),
        "scope": "synthetic covariate shift; no claim of measured future accuracy",
    }
    ledger = pd.DataFrame(
        {
            "application_id": test.application_id,
            "predicted_pd12": test_pd,
            "approved": approved.astype(int),
            "booked": booked.astype(int),
            "candidate_npv": candidate_values,
            "baseline_npv": reference_values,
        }
    )
    ledger.to_csv(
        out / "synthetic_test_ledger.csv.gz",
        index=False,
        compression={"method": "gzip", "mtime": 0},
    )
    json_write(out / "synthetic_lending.json", results)
    return results, ledger


def sql_checks(root, out, public, ledger):
    connection = sqlite3.connect(out / "analytics.sqlite")
    try:
        public.to_sql("public_test", connection, if_exists="replace", index=False)
        ledger.to_sql("synthetic_ledger", connection, if_exists="replace", index=False)
        results = {}
        for name in ["portfolio", "calibration_bands", "data_integrity"]:
            query = (root / "sql" / (name + ".sql")).read_text()
            result = pd.read_sql_query(query, connection)
            result.to_csv(out / ("sql_" + name + ".csv"), index=False)
            results[name] = result.to_dict("records")
        actual = results["portfolio"][0]
        assert np.isclose(actual["candidate_npv"], ledger.candidate_npv.sum())
        assert actual["applications"] == len(ledger)
        assert results["data_integrity"][0]["duplicate_ids"] == 0
        json_write(out / "sql_reconciliation.json", results)
        return results
    finally:
        connection.close()


def run(root: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    with threadpool_limits(limits=2):
        public, predictions = public_experiment(root, out)
        synthetic, ledger = synthetic_experiment(out)
    fraud_rows, fraud = fraud_case()
    fraud_rows.to_csv(out / "synthetic_fraud_triage.csv", index=False)
    json_write(out / "synthetic_fraud.json", fraud)
    sql = sql_checks(root, out, predictions, ledger)
    summary = {
        "public_credit_benchmark": public,
        "synthetic_lending_case": synthetic,
        "synthetic_fraud_case": fraud,
        "sql_checks": sql,
    }
    json_write(out / "summary.json", summary)
    json_write(
        out / "environment.json",
        {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "seeds": [20261130, 42, 79, 100, 200, 300, 400, 55, 91],
            "data_sha256": json.loads((root / "data/manifest.json").read_text())["snapshot_sha256"],
        },
    )
    from .reporting import render

    render(out, summary)
    return summary
