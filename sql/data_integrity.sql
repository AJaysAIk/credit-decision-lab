SELECT COUNT(*) - COUNT(DISTINCT application_id) AS duplicate_ids,
       SUM(CASE WHEN booked > approved THEN 1 ELSE 0 END) AS impossible_bookings,
       SUM(CASE WHEN predicted_pd12 < 0 OR predicted_pd12 > 1 THEN 1 ELSE 0 END) AS invalid_pd
FROM synthetic_ledger;

