-- Revenue trend, month-on-month growth and running total.
WITH m AS (SELECT month, SUM(is_completed) AS rides, SUM(fare) AS revenue FROM v_rides GROUP BY month)
SELECT month, rides, revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER w) / LAG(revenue) OVER w, 1) AS mom_growth_pct,
       SUM(revenue) OVER w                                                     AS revenue_to_date
FROM m WINDOW w AS (ORDER BY month);
