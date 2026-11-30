import numpy as np
import pytest
from fastapi.testclient import TestClient

from creditlab.api import create_app
from creditlab.economics import expected_npv
from creditlab.simulation import (
    Policy,
    choose_policy,
    cohort,
    fraud_case,
    origination_model,
    policy_values,
    takeup,
)


def test_synthetic_splits_do_not_overlap_and_generator_is_deterministic():
    a, b = cohort(100, 1), cohort(100, 2)
    assert not set(a.application_id) & set(b.application_id)
    assert a.equals(cohort(100, 1))


def test_policy_ledger_respects_approval_and_affordability_caps():
    d = cohort(300, 7)
    result, values, approved, booked = policy_values(
        d, np.full(len(d), 0.1), Policy(0.24, 3000, 0.15)
    )
    assert np.all(~booked | approved)
    assert np.all(values[~booked] == 0)
    assert result["mean_principal_booked"] <= 3000
    assert result["booked"] <= result["approved"] <= len(d)
    denied, *_ = policy_values(d, np.full(len(d), 0.2), Policy(0.24, 3000, 0.1))
    assert denied["approved"] == 0 and denied["realised_npv"] == 0


def test_rate_and_smaller_offer_reduce_assumed_take_up():
    assert takeup(0.36, 3000, 3000, 0.1) < takeup(0.18, 3000, 3000, 0.1)
    assert takeup(0.24, 1000, 3000, 0.1) < takeup(0.24, 3000, 3000, 0.1)


def test_policy_grid_selection_uses_expected_value_and_has_48_candidates():
    d = cohort(100, 5)
    chosen, grid = choose_policy(d, np.full(len(d), 0.1))
    assert len(grid) == 48
    assert grid.iloc[0].expected_npv == grid.expected_npv.max()
    assert chosen.nominal_annual_rate in [0.18, 0.24, 0.30, 0.36]


def test_separate_synthetic_origination_model_outputs_annual_probabilities():
    predict = origination_model(cohort(500, 1), cohort(200, 2))
    p = predict(cohort(200, 3))
    assert np.isfinite(p).all() and ((p >= 0) & (p <= 1)).all()


def test_fraud_triage_reports_false_positives_and_misses():
    frame, result = fraud_case()
    assert sum(
        result[k]
        for k in ["true_positives", "true_negatives", "false_positives", "false_negatives"]
    ) == len(frame)
    assert result["false_positives"] > 0 and result["false_negatives"] > 0
    assert 0 < result["precision"] < 1 and 0 < result["recall"] < 1


def test_api_scenario_matches_library_cashflows():
    with TestClient(create_app()) as c:
        r = c.post(
            "/scenario",
            json={
                "principal": 3000,
                "nominal_annual_rate": 0.24,
                "annual_pd": 0.1,
                "annual_discount": 0.08,
                "recovery_rate": 0.2,
                "acquisition_cost": 60,
            },
        )
        assert r.status_code == 200
        assert np.isclose(r.json()["expected_npv"], expected_npv(3000, 0.24, 0.1))
        assert len(r.json()["cashflows"]) == 15
        assert c.get("/health").status_code == 200


@pytest.mark.parametrize(
    "field,value",
    [
        ("principal", True),
        ("principal", -1),
        ("annual_pd", 1.1),
        ("annual_pd", "0.1"),
        ("nominal_annual_rate", 0.9),
        ("annual_discount", -0.1),
        ("customer_email", "private@example.invalid"),
    ],
)
def test_api_rejects_invalid_or_personal_fields(field, value):
    d = {
        "principal": 3000,
        "nominal_annual_rate": 0.24,
        "annual_pd": 0.1,
        "annual_discount": 0.08,
        "recovery_rate": 0.2,
    }
    d[field] = value
    with TestClient(create_app()) as c:
        assert c.post("/scenario", json=d).status_code == 422
