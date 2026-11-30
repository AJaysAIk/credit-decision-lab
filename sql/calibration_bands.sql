SELECT risk_band, COUNT(*) AS records,
       AVG(default_next_month) AS observed_default_rate,
       AVG(predicted_pd_next_month) AS mean_predicted_pd
FROM public_test
GROUP BY risk_band
ORDER BY mean_predicted_pd;

