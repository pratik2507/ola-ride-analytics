-- When do people book, and when does a ride earn the most? The two are not the same hour.
WITH hourly AS (
    SELECT hour, COUNT(*) AS bookings, SUM(is_completed) AS completed, SUM(fare) AS revenue, AVG(fare) AS avg_fare
    FROM v_rides GROUP BY hour
)
SELECT hour, bookings, completed, revenue,
       ROUND(avg_fare, 1)                                    AS avg_fare,
       ROUND(100.0 * bookings / SUM(bookings) OVER (), 2)    AS booking_share_pct,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)      AS revenue_share_pct,
       RANK() OVER (ORDER BY bookings DESC)                  AS demand_rank,
       RANK() OVER (ORDER BY avg_fare DESC)                  AS fare_rank
FROM hourly ORDER BY hour;
