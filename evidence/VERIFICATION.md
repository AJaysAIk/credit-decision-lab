# Verification — 30 November 2026

- 66 local tests passed; none failed or skipped. Includes 49 browser-calculator/Python parity cases, exhaustive default-path enumeration, cash-flow identities, Monte Carlo valuation, data/checksum/schema guards, no-test-label-selection test, synthetic policies, fraud error accounting and API validation. See local-tests.xml.
- A separate process refitted both evidence tracks from the frozen snapshot and seeds. Twenty public-model metric comparisons matched within declared tolerances; synthetic policies/bookings/NPVs, fraud counts and SQL checks passed. See local-reproduction.json.
- Real localhost HTTP health/report/scenario smoke passed. A £3,000 example at 24% nominal annual rate, 10% annual PD, 8% discount and 20% recovery produced NPV £39.075152162187614 over 15 cash-flow periods.
- Browser UI tested: the initial calculator displayed £39.08; increasing PD to 20% displayed -£109.97. Screenshot: ../docs/calculator-preview.jpg.
- Decision memo PDF and standalone plots were rendered and inspected. No client data or Zable affiliation; source data is licensed public data and annual/fraud experiments are synthetic.

Hosted CI and public hosting are not yet verified. Personal mastery, commercial lending tenure, economic prediction accuracy, real fraud performance and causal pricing response are not established by this record.
