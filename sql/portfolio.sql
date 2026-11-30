SELECT COUNT(*) AS applications, SUM(approved) AS approved,
       SUM(booked) AS booked, SUM(candidate_npv) AS candidate_npv,
       SUM(baseline_npv) AS baseline_npv,
       AVG(candidate_npv - baseline_npv) AS gain_per_applicant
FROM synthetic_ledger;

