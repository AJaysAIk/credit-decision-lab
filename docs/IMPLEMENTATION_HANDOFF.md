# Example product and data team handoff

Prepared portfolio documentation, not a client engagement or a delivered staff-training session.

## Proposed bounded pilot

Use the model only to produce shadow analytical scores on permissioned data; it must not determine customer outcomes. Agree the outcome definition, eligibility population and horizon with a domain owner first. Historical public card behaviour cannot substitute for that contract.

## Data contract to agree

- Stable application/customer keys with an appropriate approved privacy boundary.
- Application timestamp, decision timestamp and feature-as-of timestamp; reject post-decision features.
- Product, currency, principal, contract rate/fees, offered/accepted status and observed repayments.
- Default definition and event date; label maturity/censoring, recovery amounts/dates, prepayment and servicing/acquisition/funding assumptions.
- A clear distinction between eligible applicants, approvals, acceptances, funded loans and matured outcomes. An approval rate denominator is not a booked-loan denominator.

## Acceptance checks

1. No key overlap or duplicated feature-pattern leakage across intended evaluation periods; labels only used once mature.
2. A training-only baseline and a locked, dated test cohort. Calibration and policy selection use separate data.
3. Python and SQL match counts, sums, currencies, units and cash-flow timing.
4. NPV reconciles to hand-calculated zero-risk/certain-default cases and Monte Carlo simulation.
5. Price/amount response is treated as unconfirmed until evidence supports it. Do not infer causal elasticity from selection-biased historical offers.
6. Required privacy, affordability, fairness, legal and model-risk reviews occur before customer-facing use. The prototype does not certify any of them.

## Operational handoff

`POST /scenario` is a bounded hypothetical-loan calculator. It accepts no customer ID, email or demographic fields and rejects unknown/out-of-range fields. `GET /health` checks the local demo. The standalone browser calculator is parity-tested against Python in 49 edge/random cases. Serve locally; authentication, request-size/rate limits, logging/alerting and production deployment are future work.

Monitor source schema/units, missingness, score distribution, calibration on matured cohorts, outcome coverage/censoring, approval/take-up/default/NPV by relevant segments, review capacity and model/version changes. A PSI warning indicates a distribution shift, not a measured reduction in accuracy. Do not use arbitrary thresholds without reviewing population size and consequences.

Before a real rollout, document responsible owners, review cadence, rollback conditions, a champion/challenger design, outcome guardrails and customer impact. Demonstrate an actual staff explanation and comprehension check separately if training evidence is needed; this document alone does not prove influence on a real team.

