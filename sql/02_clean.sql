-- Raw text -> clean, typed tables. Rows that fail are kept in a reject table, never silently dropped.

INSERT INTO drivers SELECT driver_id, vehicle_type, joined_on FROM stg_drivers;

-- Bookings: two date formats, mixed-case labels, re-exported duplicates.
INSERT INTO bookings
WITH typed AS (
    SELECT
        booking_id,
        CASE WHEN booked_at LIKE '__/__/____%'                                    -- 31/12/2025 18:05
             THEN datetime(substr(booked_at, 7, 4) || '-' || substr(booked_at, 4, 2) || '-' || substr(booked_at, 1, 2) || substr(booked_at, 11))
             ELSE datetime(booked_at) END AS booked_at,
        customer_id,
        NULLIF(driver_id, '') AS driver_id,
        CASE lower(trim(vehicle_type))
             WHEN 'bike' THEN 'Bike' WHEN 'auto' THEN 'Auto' WHEN 'mini' THEN 'Mini'
             WHEN 'prime sedan' THEN 'Prime Sedan' WHEN 'prime suv' THEN 'Prime SUV' END AS vehicle_type,
        pickup_zone,
        drop_zone,
        CASE lower(trim(status))
             WHEN 'completed' THEN 'Completed'
             WHEN 'cancelled by customer' THEN 'Cancelled by Customer'
             WHEN 'cancelled by driver' THEN 'Cancelled by Driver'
             WHEN 'driver not found' THEN 'Driver Not Found' END AS status,
        CAST(NULLIF(distance_km, '') AS REAL) AS distance_km,
        ROW_NUMBER() OVER (PARTITION BY booking_id ORDER BY rowid) AS copy_no
    FROM stg_bookings
)
SELECT booking_id, booked_at, customer_id, driver_id, vehicle_type, pickup_zone, drop_zone, status, distance_km
FROM typed
WHERE copy_no = 1;

-- Payments: '₹1,250' stored as text, double-posted rows, test transactions with no booking.
INSERT INTO rejected_payments
SELECT p.booking_id, p.fare, p.method, 'No matching booking'
FROM stg_payments AS p
LEFT JOIN bookings AS b USING (booking_id)
WHERE b.booking_id IS NULL;

INSERT INTO payments
SELECT p.booking_id, CAST(replace(replace(MIN(p.fare), '₹', ''), ',', '') AS INTEGER), MIN(p.method)
FROM stg_payments AS p
JOIN bookings AS b USING (booking_id)
GROUP BY p.booking_id;

INSERT INTO ratings       SELECT booking_id, CAST(driver_rating AS REAL), CAST(customer_rating AS REAL) FROM stg_ratings;
INSERT INTO cancellations SELECT booking_id, cancelled_by, reason FROM stg_cancellations;

CREATE INDEX idx_bookings_time   ON bookings (booked_at);
CREATE INDEX idx_bookings_driver ON bookings (driver_id);
