# Verification — 30 November 2026

- 66 local tests passed; none failed or skipped. Includes 49 browser-calculator/Python parity cases, exhaustive default-path enumeration, cash-flow identities, Monte Carlo valuation, data/checksum/schema guards, no-test-label-selection test, synthetic policies, fraud error accounting and API validation. See local-tests.xml.
- A separate process refitted both evidence tracks from the frozen snapshot and seeds. Twenty public-model metric comparisons matched within declared tolerances; synthetic policies/bookings/NPVs, fraud counts and SQL checks passed. See local-reproduction.json.
- Real localhost HTTP health/report/scenario smoke passed. A £3,000 example at 24% nominal annual rate, 10% annual PD, 8% discount and 20% recovery produced NPV £39.075152162187614 over 15 cash-flow periods.
- Browser UI tested: the initial calculator displayed £39.08; increasing PD to 20% displayed -£109.97. Screenshot: ../docs/calculator-preview.jpg.
- Decision memo PDF and standalone plots were rendered and inspected. No client data or Zable affiliation; source data is licensed public data and annual/fraud experiments are synthetic.

Hosted checks now pass on Python 3.12 and 3.13: 66 tests in each environment, numerical reproduction and real HTTP smoke. The Pages publication also passed. [Verified workflow](https://github.com/AJaysAIk/credit-decision-lab/actions/runs/46491489497), tested code commit `d44b7b00e68469f6ae4fdc4fc63d093ff32766d9`. A Pages artifact-metadata race in the first attempt was resolved by retrying the failed publication job.

The [public report](https://ajaysaik.github.io/credit-decision-lab/), decision-memo PDF and summary JSON returned HTTP 200 and matched the recorded local files byte for byte; see public-site-verification.json. A later evidence-only commit records these results without changing executable code. Personal mastery, commercial lending tenure, economic prediction accuracy, real fraud performance and causal pricing response are not established by this record.
