-- Headline numbers for the year.
SELECT COUNT(*)                                         AS bookings,
       SUM(is_completed)                                AS completed_rides,
       ROUND(100.0 * AVG(is_completed), 1)              AS completion_rate_pct,
       SUM(fare)                                        AS revenue,
       ROUND(AVG(fare), 1)                              AS avg_fare,
       ROUND(AVG(distance_km), 1)                       AS avg_distance_km,
       ROUND(AVG(driver_rating), 2)                     AS avg_driver_rating,
       COUNT(DISTINCT customer_id)                      AS active_customers
FROM v_rides;
