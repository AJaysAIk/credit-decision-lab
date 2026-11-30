# Credit Decision Lab

A reproducible analyst portfolio project: **public next-month credit-default modelling**, followed by a **separate synthetic annual lending case** covering pricing, limits, NPV, stress, drift and fraud triage. It includes a standalone interactive report, a one-page decision memo, SQL checks and a browser/Python cash-flow calculator.

[![Credit data and economics checks](https://github.com/AJaysAIk/credit-decision-lab/actions/workflows/checks.yml/badge.svg)](https://github.com/AJaysAIk/credit-decision-lab/actions/workflows/checks.yml)

[Open interactive report](https://ajaysaik.github.io/credit-decision-lab/) · [Download decision memo](https://ajaysaik.github.io/credit-decision-lab/Decision_Memo.pdf)

## Recorded results

- **30,000 public UCI records; 5,913 held-out rows.** Validation-selected calibrated gradient boosting achieved ROC-AUC **0.7661**, Brier **0.1398** and log loss **0.4442**. The target is historical Taiwan next-month payment default, not annual UK applicant default.
- **48 pricing/limit/PD policies** compared on a separate synthetic validation cohort. On 6,000 synthetic held-out applicants, the selected policy exceeded a fixed **risk-aware** reference by **£64.74 NPV per applicant**, with a paired-bootstrap 95% interval of **£55.55–£73.16**. This is simulator output, not real business profit.
- **Downside retained:** the assumed recession reduced the selected policy's frozen-book NPV from about **£738,433 to £172,442**. A cheaper competitor reduced simulated new-business take-up. The rate selected is at the grid boundary: no real-world optimum is identified.
- **66 tests pass locally**, including cash-flow conservation, exhaustive default-path valuation, Monte Carlo checks, leakage guards, SQL/data integrity, API validation and **49 JavaScript/Python calculator parity cases**. Counts describe this suite, not a security or credit-model certification.

[Interactive report](reports/report.html) · [One-page decision memo](reports/Decision_Memo.pdf) · [Full results](reports/summary.json) · [Learning guide](docs/INTERVIEW_GUIDE.md) · [Claim boundaries](docs/EVIDENCE_MAP.md)

The self-contained `reports/report.html` opens locally with charts and a browser calculator; no server, customer data or paid API is needed. A local FastAPI equivalent is included for a product-team handoff. There is no Zable affiliation or client deployment. The project was developed with AI coding assistance; code/tests do not independently establish the owner's unaided knowledge.

![Verified browser calculator](docs/calculator-preview.jpg)

## The analyst question

**How would you connect a reliable probability estimate to a commercial decision, and show when that decision stops being sensible?**

The public dataset supports a retrospective behavioural-risk benchmark only. It has no new-loan application timestamp, pricing experiment, UK customer outcomes, recoveries, fraud labels or annual default target. The project does not silently convert its next-month probability into a personal-loan lifetime PD. Instead, annual loan economics are demonstrated with explicitly synthetic applicants, known outcome generation and a separately fitted/calibrated origination model.

```mermaid
flowchart LR
    UCI[UCI historical credit data] --> Audit[Checksum + schema + group split]
    Audit --> Benchmark[Prior / logistic / gradient boosting]
    Benchmark --> Cal[Separate calibration and validation]
    Cal --> Test[Held-out probability evaluation]
    Synth[Synthetic annual applicants] --> PD[Separate annual-PD model]
    PD --> NPV[Amortisation + default timing + recoveries]
    NPV --> Policy[Validation policy search]
    Policy --> Stress[Held-out comparison + frozen-book stress]
    Test --> Memo[Decision memo + SQL + interactive report]
    Stress --> Memo
```

## Reproduce

Requires Python 3.12/3.13 and Node.js 20+ for browser-calculator parity testing. The licensed public-data snapshot is included, so the analysis runs offline after dependency installation.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock
pip install --no-deps -e .
export LOKY_MAX_CPU_COUNT=2 OMP_NUM_THREADS=2
export MPLCONFIGDIR="$PWD/.matplotlib-cache"
pytest -q --tb=short
python -m creditlab run --output reports-rerun
python scripts/verify_reproduction.py reports reports-rerun
```

Use `CREDITLAB_NODE=/absolute/path/to/node` if Node is not on PATH. No test silently skips a missing Node executable or public data. Model fitting uses at most two numerical-library threads. The group splitter can take longer than model fitting because it keeps identical feature vectors together.

For the optional backend:

```bash
uvicorn creditlab.api:create_app --factory --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`; `/docs` describes `/scenario`, and `/health` checks the demo. Run from the repository root, or set `CREDITLAB_REPORT` to the generated HTML path. The API accepts bounded hypothetical numbers, not application records. It is not a production underwriting endpoint.

## Public benchmark design

1. Verify the snapshot checksum and schema; retain legitimate negative credit balances and document source category codes rather than treating every unusual value as an error.
2. Hash only the **19 model-input features**, excluding ID, target and demographic columns. Five stratified grouped folds allocate two folds to fitting and one each to calibration, validation and testing. Identical input vectors cannot cross partitions.
3. Fit preprocessing on training data only. Compare a prior-probability baseline, logistic regression and histogram gradient boosting, plus separately fitted sigmoid calibration. HGB iteration count is fixed; there is no early stopping on test data.
4. Select by validation log loss. Report **all** candidate test metrics, calibration bins, Brier improvement uncertainty, a limited demographic-group audit and an exploratory repayment-delay association. Neither audit establishes fairness nor the association causality.
5. Retain the split manifest, predictions and exact source/dependency versions. This is **not out-of-time validation**: ID is not a date, and all targets come from the same historical window.

## Synthetic lending experiment

Independent seeded cohorts contain 10,000 fitting, 4,000 calibration, 4,000 validation and 6,000 test applicants. A separate model estimates annual PD from origination-style synthetic features. It does not consume UCI next-month predictions.

The economics engine uses 12-month level-payment loans, a nominal annual lending rate divided by 12, a constant monthly hazard consistent with annual PD, default before the monthly payment, principal recoveries two months later, acquisition cost and monthly service cost. Cash flows are discounted at a stated **effective annual** rate. Funding opportunity cost is represented by that discount; it is not charged twice as another funding cash-flow expense. Regulatory APR, accounting ECL, taxes, prepayment, capital and fees are not modelled.

The policy grid varies nominal rates (18/24/30/36%), amount caps (£1,000/£3,000/£5,000) and PD cutoffs (8/12/18/25%), subject to non-negative-value headroom and an explicitly assumed income cap. Take-up response to price/amount and risk is assumed, not causally estimated. A fixed 24% rate, £5,000 cap, 15% PD cutoff and £20 expected-NPV gate is the main reference. The weaker approve-all reference is reported separately.

Stress outputs distinguish **re-underwriting new business** from **holding already-booked loans fixed**. The latter prevents improved rejection rules from concealing portfolio deterioration. Other outputs include break-even annual PD, a sensitivity grid, covariate-shift monitoring and a separate synthetic fraud review queue with false positives/misses reported.

## Files to inspect

| File | What to assess |
|---|---|
| `reports/Decision_Memo.pdf` | Evidence, downside, assumptions and a bounded recommendation |
| `reports/public_model.json` | Selection rule, partition sizes, baseline metrics and uncertainty |
| `reports/synthetic_lending.json` | Policy, costs, take-up assumptions, reference, stress and drift |
| `reports/sql_reconciliation.json` | Portfolio totals, calibration bands and integrity checks |
| `src/creditlab/economics.py` | Payment schedule, expected/realised cash flows and break-even PD |
| `src/creditlab/calculator.mjs` | Standalone browser implementation, checked against Python |
| `docs/INTERVIEW_GUIDE.md` | Explain decisions, reproduce a result and practise cases |
| `docs/IMPLEMENTATION_HANDOFF.md` | An example product/data-team handoff, not delivered client work |

## Limits that matter

A project creates inspectable evidence; it does not supply commercial lending tenure, real economic forecasts, observed price elasticity, validated fraud detection, a live business A/B experiment or independent case-interview performance. Demographic exclusion does not remove proxies. Bootstrap intervals condition on the fixed split/model/simulator, not uncertainty in real UK demand or recoveries. Historical-label meaning and data distribution limit any transfer. A higher price can change affordability/default behaviour in ways this simulator does not identify. Treat a grid-boundary price solution as an assumption challenge, not a pricing recommendation.

## Data attribution and sources

Public data: I-Cheng Yeh and Che-hui Lien, **Default of Credit Card Clients**, UCI Machine Learning Repository, DOI **10.24432/C55S3H**, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Original file read and target renamed; no public rows removed. Download/checksums/transformations: `data/manifest.json`. Credit amounts in that dataset are NT dollars. Synthetic GBP loans are separately generated and do not represent a currency conversion.

- [UCI data and variable descriptions](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients)
- [scikit-learn 1.7 probability calibration](https://scikit-learn.org/1.7/modules/calibration.html)
- [scikit-learn grouped stratified splitting](https://scikit-learn.org/1.7/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html)

