-- Do lower-rated drivers cancel more? Drivers with at least 20 accepted bookings, split into four equal groups.
WITH d AS (
    SELECT driver_id, AVG(driver_rating) AS rating, AVG(cancelled_by IS 'Driver') AS cancel_rate, COUNT(*) AS accepted
    FROM v_rides WHERE driver_id IS NOT NULL GROUP BY driver_id HAVING COUNT(*) >= 20
),
q AS (SELECT *, NTILE(4) OVER (ORDER BY rating) AS quartile FROM d)
SELECT quartile, COUNT(*) AS drivers, ROUND(MIN(rating), 2) AS rating_from, ROUND(MAX(rating), 2) AS rating_to,
       ROUND(100.0 * SUM(cancel_rate * accepted) / SUM(accepted), 1) AS driver_cancel_rate_pct
FROM q GROUP BY quartile ORDER BY quartile;
