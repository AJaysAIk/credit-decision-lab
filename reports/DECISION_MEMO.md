# Credit Decision Lab decision memo

Public benchmark: hist_gradient_boosting_sigmoid was chosen by validation log loss. On untouched test rows, ROC-AUC was 0.766 and Brier score 0.1398. These are next-month payment-default results for historical Taiwan accounts, not UK applicant or annual-default forecasts.

Synthetic lending case: the validation-selected policy used a 36% nominal annual rate, a £5,000 cap and 25% annual-PD cutoff. Held-out simulated NPV improved by £64.74 per applicant versus the fixed reference; paired-bootstrap 95% interval [£55.55, £73.16]. Booked default was 8.54% versus 5.41% for the reference: higher assumed margin, not a lower default rate, drives the value. This is simulation evidence, not realised company revenue.

Stress: holding original bookings fixed, the assumed recession scenario produced £172,442 NPV, versus £738,433 in the base simulation. Do not hide this exposure by showing only a policy that declines more new business.

The selected rate is on the tested grid boundary; this is not an identified real-world optimal price. Take-up elasticity, recoveries, costs and constant hazard are assumptions. Changing price/limits has no measured causal response in the public dataset.

Recommendation: use this as an analytical pilot, not a production lending policy. Before customer decisions, obtain representative, permissioned and time-stamped UK data; validate PD over the right horizon, affordability, demand, recoveries, fairness and legal requirements; then review a controlled experiment with the appropriate team.
