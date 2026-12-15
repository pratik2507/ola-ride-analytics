-- One row per booking with everything attached. Every report reads from this view.
DROP VIEW IF EXISTS v_rides;
CREATE VIEW v_rides AS
SELECT
    b.booking_id,
    b.booked_at,
    date(b.booked_at)                              AS ride_date,
    strftime('%Y-%m', b.booked_at)                 AS month,
    CAST(strftime('%H', b.booked_at) AS INTEGER)   AS hour,
    CASE strftime('%w', b.booked_at) WHEN '0' THEN 'Sun' WHEN '1' THEN 'Mon' WHEN '2' THEN 'Tue' WHEN '3' THEN 'Wed'
         WHEN '4' THEN 'Thu' WHEN '5' THEN 'Fri' ELSE 'Sat' END AS weekday,
    CASE WHEN strftime('%w', b.booked_at) IN ('0', '6') THEN 'Weekend' ELSE 'Weekday' END AS day_type,
    b.customer_id,
    b.driver_id,
    b.vehicle_type,
    b.pickup_zone,
    b.drop_zone,
    b.status,
    b.status = 'Completed'                         AS is_completed,
    b.distance_km,
    p.fare,
    p.method                                       AS payment_method,
    r.driver_rating,
    r.customer_rating,
    c.cancelled_by,
    c.reason                                       AS cancel_reason
FROM bookings AS b
LEFT JOIN payments      AS p USING (booking_id)
LEFT JOIN ratings       AS r USING (booking_id)
LEFT JOIN cancellations AS c USING (booking_id);
