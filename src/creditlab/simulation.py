from dataclasses import asdict, dataclass
from itertools import product

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .economics import DEFAULT_ASSUMPTIONS, default_months, expected_npv, realised_npv
from .modelling import SigmoidCalibration

ORIGINATION_FEATURES = ["risk_score", "debt_ratio", "log_income", "recent_misses"]


def cohort(n, seed):
    rng = np.random.default_rng(seed)
    income = np.exp(rng.normal(np.log(32000), 0.35, n))
    score = rng.uniform(0, 1, n)
    debt = rng.beta(2, 5, n)
    misses = rng.poisson(0.3, n).clip(0, 4)
    true_pd = expit(-5.2 + 3.4 * score + 2.8 * debt + 0.6 * misses)
    default_u, acceptance_u = rng.random(n), rng.random(n)
    return pd.DataFrame(
        {
            "application_id": [f"synthetic-{seed}-{i}" for i in range(n)],
            "risk_score": score,
            "debt_ratio": debt,
            "income": income,
            "log_income": np.log(income),
            "recent_misses": misses,
            "requested": rng.uniform(1000, 6500, n),
            "true_pd12": true_pd,
            "default_u": default_u,
            "acceptance_u": acceptance_u,
            "default_12m": (default_u < true_pd).astype(int),
        }
    )


def origination_model(train, calibration):
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1, max_iter=1000))
    model.fit(train[ORIGINATION_FEATURES], train.default_12m)
    calibrator = SigmoidCalibration().fit(
        model.predict_proba(calibration[ORIGINATION_FEATURES])[:, 1],
        calibration.default_12m,
    )

    def predict(data):
        return calibrator.predict(model.predict_proba(data[ORIGINATION_FEATURES])[:, 1])

    return predict


@dataclass(frozen=True)
class Policy:
    nominal_annual_rate: float
    principal_cap: float
    pd_cutoff: float
    minimum_expected_npv: float = 20


def takeup(rate, principal, requested, risk, competitor_rate=0.24):
    """Assumed response, NOT a causal demand estimate fitted to public credit data."""
    return expit(1 - 8 * (rate - competitor_rate) - 1.2 * (1 - principal / requested) + 1.5 * risk)


def policy_values(
    data,
    predicted_pd,
    policy,
    assumptions=DEFAULT_ASSUMPTIONS,
    hazard_multiplier=1,
    competitor_rate=0.24,
):
    principal = np.minimum.reduce(
        [
            data.requested.to_numpy(),
            np.full(len(data), policy.principal_cap),
            0.15 * data.income.to_numpy(),
        ]
    )
    rate = policy.nominal_annual_rate
    predicted_stress = 1 - (1 - predicted_pd) ** hazard_multiplier
    true_stress = 1 - (1 - data.true_pd12.to_numpy()) ** hazard_multiplier
    npv = expected_npv(principal, rate, predicted_stress, assumptions)
    approved = (predicted_stress <= policy.pd_cutoff) & (npv >= policy.minimum_expected_npv)
    predicted_takeup = takeup(rate, principal, data.requested, predicted_stress, competitor_rate)
    actual_takeup = takeup(rate, principal, data.requested, true_stress, competitor_rate)
    booked = approved & (data.acceptance_u.to_numpy() < actual_takeup)
    months = default_months(true_stress, data.default_u.to_numpy())
    realised = np.where(booked, realised_npv(principal, rate, months, assumptions), 0)
    predicted = np.where(approved, npv * predicted_takeup, 0)
    count = int(booked.sum())
    result = {
        **asdict(policy),
        "applicants": len(data),
        "approved": int(approved.sum()),
        "booked": count,
        "approval_rate": float(approved.mean()),
        "booked_rate": float(booked.mean()),
        "expected_npv": float(predicted.sum()),
        "realised_npv": float(realised.sum()),
        "npv_per_applicant": float(realised.mean()),
        "median_npv_per_applicant": float(np.median(realised)),
        "npv_p05": float(np.quantile(realised, 0.05)),
        "npv_p95": float(np.quantile(realised, 0.95)),
        "npv_per_booked": float(realised.sum() / count) if count else None,
        "default_rate_booked": float(np.mean(months[booked] <= assumptions.term_months))
        if count
        else None,
        "mean_principal_booked": float(principal[booked].mean()) if count else None,
        "median_principal_booked": float(np.median(principal[booked])) if count else None,
    }
    return result, realised, approved, booked


def choose_policy(validation, predicted_pd):
    rows = []
    for rate, cap, cutoff in product(
        [0.18, 0.24, 0.30, 0.36], [1000, 3000, 5000], [0.08, 0.12, 0.18, 0.25]
    ):
        policy = Policy(rate, cap, cutoff)
        result, *_ = policy_values(validation, predicted_pd, policy)
        rows.append(result)
    frame = pd.DataFrame(rows).sort_values(
        ["expected_npv", "nominal_annual_rate", "principal_cap", "pd_cutoff"],
        ascending=[False, True, True, True],
    )
    best = frame.iloc[0]
    return Policy(
        float(best.nominal_annual_rate), float(best.principal_cap), float(best.pd_cutoff)
    ), frame


def paired_policy_interval(candidate, baseline, draws=600, seed=91):
    delta = np.asarray(candidate) - np.asarray(baseline)
    rng = np.random.default_rng(seed)
    means = [delta[rng.integers(0, len(delta), len(delta))].mean() for _ in range(draws)]
    return {
        "mean_delta_per_applicant": float(delta.mean()),
        "percentile_95_interval": np.quantile(means, [0.025, 0.975]).tolist(),
        "draws": draws,
        "scope": ("synthetic bootstrap conditional on simulator/model/policies; not UK revenue"),
    }


def fraud_case(n=2000, seed=55):
    """Separate, labelled synthetic triage exercise; no UCI fraud labels exist."""
    rng = np.random.default_rng(seed)
    truth = rng.random(n) < 0.06
    velocity = rng.poisson(1, n) + truth * rng.integers(1, 6, n)
    mismatch = rng.random(n) < np.where(truth, 0.65, 0.04)
    review = (velocity >= 4) | mismatch
    rows = pd.DataFrame(
        {
            "case_id": [f"fake-case-{i}" for i in range(n)],
            "device_applications_24h": velocity,
            "bank_detail_mismatch": mismatch,
            "synthetic_fraud": truth,
            "review": review,
        }
    )
    tp, fp = int((review & truth).sum()), int((review & ~truth).sum())
    fn, tn = int((~review & truth).sum()), int((~review & ~truth).sum())
    return rows, {
        "cases": n,
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "true_negatives": tn,
        "precision": tp / (tp + fp),
        "recall": tp / (tp + fn),
        "review_rate": float(review.mean()),
        "scope": "seeded synthetic review signals, not proof of fraud or production performance",
    }
