from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class Assumptions:
    term_months: int = 12
    annual_discount: float = 0.08  # effective annual opportunity/funding discount
    recovery_rate: float = 0.20
    recovery_lag: int = 2
    acquisition_cost: float = 60
    monthly_service_cost: float = 2

    def __post_init__(self):
        if isinstance(self.term_months, bool) or not isinstance(self.term_months, int):
            raise ValueError("Term must be an integer")
        if not 1 <= self.term_months <= 60:
            raise ValueError("Term out of bounds")
        if isinstance(self.recovery_lag, bool) or not isinstance(self.recovery_lag, int):
            raise ValueError("Recovery lag must be an integer")
        values = list(asdict(self).values())
        if not np.isfinite(values).all() or not 0 <= self.annual_discount <= 1:
            raise ValueError("Invalid finite discount assumptions")
        if not 0 <= self.recovery_rate <= 1 or not 0 <= self.recovery_lag <= 24:
            raise ValueError("Invalid recovery assumptions")
        if self.acquisition_cost < 0 or self.monthly_service_cost < 0:
            raise ValueError("Costs cannot be negative")


DEFAULT_ASSUMPTIONS = Assumptions()


def inputs(principal, apr, pd12):
    p, a, d = np.broadcast_arrays(
        np.asarray(principal, float), np.asarray(apr, float), np.asarray(pd12, float)
    )
    if not all(np.isfinite(v).all() for v in (p, a, d)):
        raise ValueError("Inputs must be finite")
    if (p <= 0).any() or (a < 0).any() or (a > 1).any() or (d < 0).any() or (d > 1).any():
        raise ValueError("Invalid principal, nominal annual lending rate or annual PD")
    return p, a, d


def monthly_hazard(pd12):
    pd12 = np.asarray(pd12, float)
    if not np.isfinite(pd12).all() or (pd12 < 0).any() or (pd12 > 1).any():
        raise ValueError("Annual PD must be finite and within [0,1]")
    with np.errstate(divide="ignore"):
        return -np.expm1(np.log1p(-pd12) / 12)


def schedule(principal, apr, term=12):
    if isinstance(term, bool) or not isinstance(term, int) or not 1 <= term <= 60:
        raise ValueError("Term must be an integer within [1,60]")
    p, a, _ = inputs(principal, apr, 0)
    r = a / 12  # contract uses nominal annual rate, not regulatory APR
    # Avoid a divide-by-zero warning at a zero contractual rate.
    denominator = -np.expm1(-term * np.log1p(r))
    payment = np.divide(p * r, denominator, out=np.array(p / term), where=r != 0)
    balances = [p.copy()]
    for _ in range(term):
        balances.append(np.maximum(0, balances[-1] * (1 + r) - payment))
    return payment, np.stack(balances)


def expected_cashflows(principal, apr, pd12, assumptions=DEFAULT_ASSUMPTIONS):
    p, a, d = inputs(principal, apr, pd12)
    pay, balances = schedule(p, a, assumptions.term_months)
    h = monthly_hazard(d)
    flows = np.zeros((assumptions.term_months + assumptions.recovery_lag + 1,) + p.shape)
    flows[0] = -p - assumptions.acquisition_cost
    for m in range(1, assumptions.term_months + 1):
        opening_survival = (1 - h) ** (m - 1)
        default_mass = opening_survival * h
        flows[m] += opening_survival * ((1 - h) * pay - assumptions.monthly_service_cost)
        flows[m + assumptions.recovery_lag] += (
            default_mass * balances[m - 1] * assumptions.recovery_rate
        )
    return flows


def discount(flows, annual_discount):
    factor = (1 + annual_discount) ** (np.arange(len(flows)) / 12)
    return np.sum(flows / factor.reshape((-1,) + (1,) * (flows.ndim - 1)), axis=0)


def expected_npv(principal, apr, pd12, assumptions=DEFAULT_ASSUMPTIONS):
    return discount(
        expected_cashflows(principal, apr, pd12, assumptions), assumptions.annual_discount
    )


def realised_npv(principal, apr, default_month, assumptions=DEFAULT_ASSUMPTIONS):
    p, a, _ = inputs(principal, apr, 0)
    pay, balances = schedule(p, a, assumptions.term_months)
    default_month = np.broadcast_to(default_month, p.shape)
    if not np.isfinite(default_month).all() or (default_month < 1).any():
        raise ValueError("Default month must be positive and finite")
    if not np.equal(default_month, np.floor(default_month)).all():
        raise ValueError("Default month must be integral")
    result = -p - assumptions.acquisition_cost
    for m in range(1, assumptions.term_months + 1):
        active = default_month >= m
        survives = default_month > m
        result = result + (survives * pay - active * assumptions.monthly_service_cost) / (
            (1 + assumptions.annual_discount) ** (m / 12)
        )
        result = result + (default_month == m) * balances[m - 1] * assumptions.recovery_rate / (
            (1 + assumptions.annual_discount) ** ((m + assumptions.recovery_lag) / 12)
        )
    return result


def default_months(pd12, uniforms):
    uniforms = np.asarray(uniforms, float)
    if not np.isfinite(uniforms).all() or (uniforms < 0).any() or (uniforms >= 1).any():
        raise ValueError("Uniform samples must be within [0,1)")
    h = monthly_hazard(pd12)
    with np.errstate(divide="ignore", invalid="ignore"):
        raw = np.floor(np.log1p(-np.asarray(uniforms)) / np.log1p(-h)) + 1
    return np.where(h == 0, 999, np.where(h == 1, 1, np.minimum(raw, 999))).astype(int)


def break_even_pd(principal, rate, assumptions=DEFAULT_ASSUMPTIONS):
    """Annual PD where expected NPV crosses zero under the stated loan assumptions."""
    from scipy.optimize import brentq

    if expected_npv(principal, rate, 0, assumptions) < 0:
        return None
    if expected_npv(principal, rate, 1, assumptions) >= 0:
        return 1.0
    return float(brentq(lambda p: float(expected_npv(principal, rate, p, assumptions)), 0, 1))
