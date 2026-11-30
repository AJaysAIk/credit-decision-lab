# What this project changes in the Zable application

| Previous gap | New completed evidence | What remains |
|---|---|---|
| No direct credit-default project | Public 30,000-row card-default benchmark, separate calibration/validation/test, probability metrics and exploratory association | Historical Taiwan behavioural outcome, not UK new-applicant risk or commercial tenure |
| No NPV model | Auditable amortisation, annual PD/hazard, costs, recoveries, timing/discount conventions, break-even PD, Python/browser parity | Actual cost/recovery/funding assumptions, capital, prepayment, fees and regulatory/accounting treatment |
| Lending strategy/limits | Validation search over 48 rate/cap/PD policies with a risk-aware fixed reference and held-out synthetic comparison | Permissioned real applicant data, affordability evidence and causal off-policy/experimental validation |
| Pricing/competition | Explicit take-up assumption, grid-boundary diagnostic, cheaper-competitor scenario and break-even analysis | Observed elasticity and feedback of price on default/affordability |
| Economic sensitivity | Default-hazard, recovery/discount stress, fixed-book vs new-business results, covariate-drift injection | Empirically estimated macroeconomic forecast or out-of-time validation |
| Fraud analysis | Separate 2,000-case synthetic review queue with false positives and missed cases reported | Real labels, adversarial adaptation, review-capacity economics and production validation |
| Hypothesis testing | Exploratory repayment-delay association, paired probability-error bootstrap and paired simulated policy comparison | A real business experiment; intervals condition on fixed models/simulator |
| Explain findings and support implementation | One-page decision memo, readable charts, interactive calculator, SQL reconciliation and example handoff | An actual presentation, stakeholder decision change or real team training |
| Independent case performance | Exercises, numeric answer key and a code walkthrough are provided | The candidate must practise and demonstrate this personally |

The project materially strengthens portfolio alignment; it cannot turn every weakness into independently established expertise. Do not label the synthetic NPV as revenue earned, a real customer gain or a Zable result. Do not present all 66 tests as authored without AI assistance if asked about implementation. Source/CI/test records describe the work, not a hiring guarantee.

## CV-ready claims after verification

- Benchmarked next-month default risk on 30,000 public credit records; the validation-selected calibrated model achieved 0.766 ROC-AUC on 5,913 held-out rows.
- Built an NPV simulator and compared 48 pricing/limit policies on separate synthetic cohorts; evaluated 6,000 held-out applicants and tested adverse default/recovery assumptions.
- Reconciled policy outcomes in SQL and explained assumptions and downside in a decision memo and an interactive calculator.

These are **project** bullets, not Platvix duties. Actual public repository/hosted verification links should be added only once published and checked. No new commercial employment or customer deployment is created by this work.
