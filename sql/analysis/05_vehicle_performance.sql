-- Which vehicle types carry the revenue, and which fail to complete?
SELECT vehicle_type,
       COUNT(*)                                                        AS bookings,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)              AS booking_share_pct,
       ROUND(100.0 * AVG(is_completed), 1)                             AS completion_rate_pct,
       SUM(fare)                                                       AS revenue,
       ROUND(100.0 * SUM(fare) / SUM(SUM(fare)) OVER (), 1)            AS revenue_share_pct,
       ROUND(AVG(fare), 1)                                             AS revenue_per_ride,
       ROUND(1.0 * SUM(fare) / SUM(distance_km), 1)                    AS revenue_per_km,
       ROUND(AVG(driver_rating), 2)                                    AS avg_driver_rating
FROM v_rides GROUP BY vehicle_type ORDER BY revenue DESC;
