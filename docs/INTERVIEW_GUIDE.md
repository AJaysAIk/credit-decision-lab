# Explain the work, then test your understanding

## A concise project explanation

“I built a credit analytics case study with two separate evidence tracks. On 30,000 public historical card records, I compared and calibrated probability models without using the final test partition to select them. Then I built a separate synthetic annual-loan case linking PD to amortising cash flows, NPV, pricing and lending limits. I compared policies on held-out synthetic applicants, retained a risk-aware reference and showed how results deteriorate under stress. The important limitation is that the public target is next-month Taiwan payment default; it cannot validate annual UK applicant lending or price elasticity.”

Use this only after running and understanding the work yourself. Explain AI coding assistance and distinguish what you personally reviewed, modified and reproduced. Do not claim you deployed an underwriting policy or earned real lending profit.

## Decisions you need to explain

1. **Why two tracks?** The UCI outcome does not have the horizon, population or cash flows needed for the annual loan case. Annualising its monthly default would invent a relationship. The synthetic annual PD model is separately generated/trained/calibrated.
2. **Why a grouped split?** Identical model-input vectors cannot appear in training and test. Grouping ignores the target. It reduces memorisation leakage; it does not create chronological evidence. There are 12,094 fitting, 6,040 calibration, 5,953 validation and 5,913 test rows.
3. **What is calibration?** A model predicting 10% should default about 10% of the time among comparable cases. Ranking (ROC-AUC) and probability error (Brier/log loss) measure different things. Calibration is fitted on a separate partition; model choice uses validation log loss.
4. **What is the baseline?** The public prior uses the training default fraction. The main lending comparator is a fixed risk-aware rule, not an intentionally reckless approve-all lender. Show all candidate metrics and both lending references.
5. **Why not accuracy?** The public cohort's default fraction is 22.12%; predicting non-default for everyone already looks accurate. Lending economics need useful probabilities and calibration, not only a hard class label.
6. **How does annual PD become monthly hazard?** With constant hazard, `h = 1-(1-PD12)^(1/12)`. Survival through 12 months is `(1-h)^12`. This is an assumed timing model, not an empirical finding about real default timing. A stress multiplier m acts on cumulative log-survival hazard: p_stress = 1-(1-p)^m, which stays within [0,1]; it is not an unrestricted p*m calculation.
7. **Where does NPV come from?** Time-zero principal/acquisition outflow; surviving monthly repayments; service costs while active; recovery on opening principal after default and a delay. Discount expected cash flows by an effective annual opportunity-cost assumption. Do not charge funding twice.
8. **Why is the rate not regulatory APR?** The model uses a nominal annual contract rate divided by 12. It does not compute all legally required APR conventions or additional fees.
9. **What did the price result tell you?** The selected rate is the grid maximum. The correct next step is to challenge demand/default/affordability assumptions and seek a valid experiment, not claim the optimum price was discovered.
10. **Why show a frozen book?** Declining more future applications under stress does not protect loans already funded. Holding original bookings fixed isolates that downside; the assumed recession cut NPV from about £738k to £172k.
11. **What does the bootstrap interval cover?** Synthetic applicant sampling conditional on fixed model, simulator and policies. It does not include uncertainty in actual UK demand, recoveries, economic shocks, training selection or Zable's economics.
12. **What does fraud precision mean here?** Only performance on deliberately generated review signals and known synthetic labels. The public data has no fraud labels. A review flag is not proof of fraud; false positives and misses are shown.
13. **What did SQL verify?** Aggregate booking counts/NPVs match Python; calibration bands reconcile; duplicate IDs, invalid PDs and bookings without approval are zero. These are data checks, not an accounting audit.
14. **What would you do with real data?** Define the population/outcome/horizon; obtain permitted, timestamped data and matured labels; fit on earlier periods; retain out-of-time cohorts; validate calibration, segments, affordability and fairness; quantify costs and demand with the appropriate teams; monitor a controlled rollout.

## Practical exercises before relying on the CV entry

- Run `pytest` and reproduce the report in a new directory. Read the verification output.
- Change acquisition cost from £60 to £120. Predict how break-even PD and NPV change before running it. Explain the observed result.
- Replace the 20% recovery assumption with zero and extend recovery lag. Explain why recoveries should depend on an evidence-backed process in a real lender.
- Inspect `data.py`, `modelling.py`, `economics.py` and `simulation.py` in order. Trace a test record and a synthetic application through the pipeline without asking AI to narrate it for you.
- Add a new meaningful failure test, make it fail deliberately, fix the implementation and record the actual change.
- Explain why randomly generated cohorts are not out-of-time real-world validation. Design a timestamp/label-maturity contract that would permit a real temporal backtest.

## A two-day learning schedule

Day one: two hours on the data/split/model selection and metrics; two hours tracing cash flows by hand; one hour changing assumptions; one hour explaining the memo out loud.

Day two: two hours of independent numeracy/case practice; two hours reproducing/modifying tests and SQL; one hour on product handoff and monitoring; one hour delivering a five-minute recommendation and answering challenges. Adjust the schedule to your actual availability; this is a study plan, not proof that it has been completed.

The strongest interview signal is a clear decision you can defend, a limitation you noticed and a change you can implement yourself. No project guarantees an interview or replaces the employer's independent assessments.

