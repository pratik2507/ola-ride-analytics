-- Run after every build. Each row must end in ok = 1, otherwise run.py stops.
-- A join that duplicates rows ("fan-out") inflates revenue without any error message,
-- so row counts and totals are compared before and after the joins.

SELECT 'bookings: one row per distinct raw booking' AS check_name,
       (SELECT COUNT(DISTINCT booking_id) FROM stg_bookings) AS expected,
       (SELECT COUNT(*) FROM bookings) AS actual,
       (SELECT COUNT(DISTINCT booking_id) FROM stg_bookings) = (SELECT COUNT(*) FROM bookings) AS ok
UNION ALL
SELECT 'v_rides: joins did not add or drop rows',
       (SELECT COUNT(*) FROM bookings), (SELECT COUNT(*) FROM v_rides),
       (SELECT COUNT(*) FROM bookings) = (SELECT COUNT(*) FROM v_rides)
UNION ALL
SELECT 'v_rides: revenue equals the payments table',
       (SELECT SUM(fare) FROM payments), (SELECT SUM(fare) FROM v_rides),
       (SELECT SUM(fare) FROM payments) = (SELECT SUM(fare) FROM v_rides)
UNION ALL
SELECT 'payments: accepted + rejected = distinct raw payments',
       (SELECT COUNT(DISTINCT booking_id) FROM stg_payments),
       (SELECT COUNT(*) FROM payments) + (SELECT COUNT(*) FROM rejected_payments),
       (SELECT COUNT(DISTINCT booking_id) FROM stg_payments) = (SELECT COUNT(*) FROM payments) + (SELECT COUNT(*) FROM rejected_payments)
UNION ALL
SELECT 'completed rides without a payment', 0, COUNT(*), COUNT(*) = 0 FROM v_rides WHERE is_completed AND fare IS NULL
UNION ALL
SELECT 'payments on rides that never completed', 0, COUNT(*), COUNT(*) = 0 FROM v_rides WHERE NOT is_completed AND fare IS NOT NULL
UNION ALL
SELECT 'cancelled rides without a reason', 0, COUNT(*), COUNT(*) = 0 FROM v_rides WHERE status LIKE 'Cancelled%' AND cancel_reason IS NULL;
