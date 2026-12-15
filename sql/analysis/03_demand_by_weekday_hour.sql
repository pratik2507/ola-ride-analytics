-- Heatmap input: average bookings per day for each weekday and hour.
WITH days AS (SELECT weekday, COUNT(DISTINCT ride_date) AS n FROM v_rides GROUP BY weekday)
SELECT r.weekday, r.hour, ROUND(1.0 * COUNT(*) / d.n, 2) AS avg_bookings
FROM v_rides AS r JOIN days AS d USING (weekday)
GROUP BY r.weekday, r.hour, d.n
ORDER BY CASE r.weekday WHEN 'Mon' THEN 1 WHEN 'Tue' THEN 2 WHEN 'Wed' THEN 3 WHEN 'Thu' THEN 4 WHEN 'Fri' THEN 5 WHEN 'Sat' THEN 6 ELSE 7 END, r.hour;
