# Independent case practice

These are original preparation exercises, not questions from Zable's assessment. Attempt the questions without AI first, then explain the reasoning aloud. The calculations use the project's explicit hypothetical assumptions.

## Questions

1. Portfolio A has 1,000 loans and 40 defaults; B has 3,000 loans and 240 defaults. What is the combined default rate? Why is averaging the two percentages wrong?
2. A metric rises from 74% to 91%. Give its percentage-point change and relative percentage increase.
3. Under constant hazard, what monthly default probability produces a 12-month PD of 12%? Why is 12%/12 only an approximation?
4. What is the monthly payment on a £3,000, 12-month loan at a 24% nominal annual rate, ignoring fees?
5. Using that loan, annual PD 10%, recovery 20% of opening principal two months after default, 8% effective annual discount, £60 acquisition and £2 active-month servicing, what is expected NPV? What would make it negative?
6. For those assumptions, what annual PD makes expected NPV approximately zero?
7. A review rule flags 206 synthetic cases, 112 truly positive. There are 129 positives in total. Compute precision, recall and false positives. Should everyone flagged be called a fraudster?
8. Why can an algorithm with 78% accuracy be unhelpful on this public dataset?
9. If the cheapest competitor reduces its price, which assumptions could change in your model? Why does this not change payments on loans already booked under fixed contracts?
10. Why can't a next-month Taiwan card-default probability simply be used as annual UK applicant PD? What data would you request before making a recommendation?

## Answer key

1. (40+240)/(1,000+3,000) = 7%. The unweighted average is 6%; it ignores unequal portfolio sizes.
2. +17 percentage points; (91-74)/74 ≈ 22.97% relative increase.
3. 1-(1-.12)^(1/12) ≈ 1.0596% per month. Survival compounds rather than adding.
4. £283.6787899. Use a 2% monthly contractual rate and the annuity payment formula.
5. About £39.0752. More defaults, higher servicing/acquisition, lower recoveries or a higher discount generally weaken value in this example. Costs and default timing matter; PD alone does not determine NPV.
6. About 12.6581%, under these specific assumptions. It is not a generic lending cutoff.
7. Precision 112/206 = 54.37%; recall 112/129 = 86.82%; false positives 94. A review flag is not proof of fraud, and these labels were synthetically generated.
8. About 77.88% of source outcomes are non-default. Predicting non-default for everyone looks accurate while providing no useful ranking; probability calibration also matters for value.
9. Take-up, applicant mix and adverse selection may change; none is causally estimated here. Frozen-book contractual cash flows do not change just because a competitor offers a cheaper new product.
10. Population, product, horizon, era, geography, selection, recoveries and decision-time information differ. Request permissioned, timestamped application and cash-flow data, matured labels, product costs, offered/accepted terms, recovery/prepayment data and reviewed affordability/fairness constraints. A controlled experiment may be needed to identify pricing response.

After checking, rerun one calculation in the browser and trace the matching Python implementation. Correctly reasoning through an unfamiliar variant is stronger evidence than memorising these answers.
