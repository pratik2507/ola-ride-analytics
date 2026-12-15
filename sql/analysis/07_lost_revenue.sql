-- What unfulfilled bookings are worth at rush hour and outside it.
-- Estimate: each failed booking is valued at the average completed fare for its vehicle type and period.
WITH tagged AS (
    SELECT *, CASE WHEN day_type = 'Weekday' AND hour IN (8, 9, 17, 18, 19) THEN 'Weekday rush hour' ELSE 'Other hours' END AS period
    FROM v_rides
),
fares AS (SELECT period, vehicle_type, AVG(fare) AS avg_fare FROM tagged WHERE is_completed GROUP BY period, vehicle_type)
SELECT t.period, COUNT(*) AS bookings,
       ROUND(100.0 * AVG(t.is_completed), 1)                            AS completion_rate_pct,
       ROUND(100.0 * AVG(t.status = 'Driver Not Found'), 1)             AS driver_not_found_pct,
       ROUND(100.0 * AVG(t.status = 'Cancelled by Driver'), 1)          AS driver_cancelled_pct,
       ROUND(100.0 * AVG(t.status = 'Cancelled by Customer'), 1)        AS customer_cancelled_pct,
       CAST(SUM(CASE WHEN NOT t.is_completed THEN f.avg_fare END) AS INTEGER) AS estimated_lost_revenue
FROM tagged AS t JOIN fares AS f USING (period, vehicle_type)
GROUP BY t.period ORDER BY t.period DESC;
