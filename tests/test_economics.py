from dataclasses import replace

import numpy as np
import pytest

from creditlab.economics import (
    Assumptions,
    default_months,
    discount,
    expected_cashflows,
    expected_npv,
    monthly_hazard,
    realised_npv,
    schedule,
)


@pytest.mark.parametrize("rate", [0.0, 0.12, 0.24, 0.6])
def test_amortisation_returns_principal_with_no_residual(rate):
    payment, balance = schedule(3000, rate)
    assert balance[0] == 3000 and abs(balance[-1]) < 1e-8
    assert np.all(np.diff(balance) <= 0)
    interest = balance[:-1] * rate / 12
    assert np.isclose(12 * payment - interest.sum(), 3000)


def test_no_risk_no_costs_discounted_at_contract_yield_has_zero_npv():
    nominal = 0.24
    discount_rate = (1 + nominal / 12) ** 12 - 1
    a = Assumptions(annual_discount=discount_rate, acquisition_cost=0, monthly_service_cost=0)
    assert abs(expected_npv(3000, nominal, 0, a)) < 1e-8


@pytest.mark.parametrize("pd", [0, 0.05, 0.5, 1])
def test_annual_pd_is_reconstructed_by_monthly_hazard(pd):
    assert np.isclose(1 - (1 - monthly_hazard(pd)) ** 12, pd)


def test_certain_immediate_default_matches_hand_calculation():
    a = Assumptions()
    expected = -3000 - 60 - 2 / (1.08 ** (1 / 12)) + 600 / (1.08 ** (3 / 12))
    assert np.isclose(expected_npv(3000, 0.24, 1, a), expected)
    assert np.isclose(realised_npv(3000, 0.24, 1, a), expected)


def test_certain_survival_expected_and_realised_match():
    assert np.isclose(expected_npv(3000, 0.24, 0), realised_npv(3000, 0.24, 999))


def test_expected_cashflows_match_enumerated_default_paths():
    pd = 0.13
    h = float(monthly_hazard(pd))
    total = (1 - h) ** 12 * realised_npv(3000, 0.24, 999)
    for month in range(1, 13):
        total += (1 - h) ** (month - 1) * h * realised_npv(3000, 0.24, month)
    assert np.isclose(total, expected_npv(3000, 0.24, pd))


def test_monte_carlo_recovers_expected_value_within_sampling_error():
    rng = np.random.default_rng(17)
    month = default_months(0.12, rng.random(100000))
    values = realised_npv(np.full(100000, 3000), 0.24, month)
    se = values.std(ddof=1) / np.sqrt(len(values))
    assert abs(values.mean() - expected_npv(3000, 0.24, 0.12)) < 4 * se


def test_more_default_and_cost_reduce_value_recovery_increases_it():
    a = Assumptions()
    base = expected_npv(3000, 0.24, 0.1, a)
    assert expected_npv(3000, 0.24, 0.2, a) < base
    assert expected_npv(3000, 0.24, 0.1, replace(a, acquisition_cost=100)) < base
    assert expected_npv(3000, 0.24, 0.1, replace(a, recovery_rate=0.5)) > base
    assert expected_npv(3000, 0.24, 0.1, replace(a, recovery_lag=5)) < base


def test_cost_free_cashflows_scale_with_principal():
    a = Assumptions(acquisition_cost=0, monthly_service_cost=0)
    assert np.isclose(expected_npv(2000, 0.24, 0.1, a), 2 * expected_npv(1000, 0.24, 0.1, a))


@pytest.mark.parametrize("value", [-1, 1.1, np.nan, np.inf])
def test_invalid_pd_fails(value):
    with pytest.raises(ValueError):
        monthly_hazard(value)


@pytest.mark.parametrize(
    "principal,rate,pd",
    [(0, 0.2, 0.1), (-1, 0.2, 0.1), (1000, -0.1, 0.1), (1000, 1.1, 0.1), (1000, 0.2, np.inf)],
)
def test_invalid_cashflow_inputs_fail(principal, rate, pd):
    with pytest.raises(ValueError):
        expected_npv(principal, rate, pd)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"term_months": 0},
        {"term_months": True},
        {"term_months": 1.5},
        {"recovery_rate": 1.1},
        {"recovery_lag": -1},
        {"recovery_lag": 1.5},
        {"annual_discount": np.inf},
        {"acquisition_cost": -1},
        {"monthly_service_cost": -1},
    ],
)
def test_invalid_assumptions_fail(kwargs):
    with pytest.raises(ValueError):
        Assumptions(**kwargs)


@pytest.mark.parametrize("uniform", [-0.1, 1, np.nan])
def test_invalid_uniform_fails(uniform):
    with pytest.raises(ValueError):
        default_months(0.1, uniform)


def test_zero_and_one_pd_default_month_edges():
    assert default_months(0, 0.5) == 999
    assert default_months(1, 0.5) == 1


def test_vector_and_scalar_evaluations_match():
    p = np.array([1000, 3000, 5000])
    risk = np.array([0.05, 0.1, 0.2])
    assert np.allclose(
        expected_npv(p, 0.24, risk),
        [expected_npv(x, 0.24, y) for x, y in zip(p, risk, strict=True)],
    )
    flows = expected_cashflows(p, 0.24, risk)
    assert np.allclose(discount(flows, 0.08), expected_npv(p, 0.24, risk))
