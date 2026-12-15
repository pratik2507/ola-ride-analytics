-- Staging tables hold the raw files exactly as received (everything is text).
-- Clean tables carry types and constraints, so bad rows cannot slip in.
-- Dialect: SQLite 3.

DROP TABLE IF EXISTS stg_bookings;      DROP TABLE IF EXISTS stg_payments;
DROP TABLE IF EXISTS stg_ratings;       DROP TABLE IF EXISTS stg_cancellations;
DROP TABLE IF EXISTS stg_drivers;
CREATE TABLE stg_bookings (booking_id TEXT, booked_at TEXT, customer_id TEXT, driver_id TEXT, vehicle_type TEXT,
                           pickup_zone TEXT, drop_zone TEXT, status TEXT, distance_km TEXT);
CREATE TABLE stg_payments (booking_id TEXT, fare TEXT, method TEXT);
CREATE TABLE stg_ratings (booking_id TEXT, driver_rating TEXT, customer_rating TEXT);
CREATE TABLE stg_cancellations (booking_id TEXT, cancelled_by TEXT, reason TEXT);
CREATE TABLE stg_drivers (driver_id TEXT, vehicle_type TEXT, joined_on TEXT);

DROP TABLE IF EXISTS ratings;  DROP TABLE IF EXISTS cancellations;  DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS bookings; DROP TABLE IF EXISTS drivers;        DROP TABLE IF EXISTS rejected_payments;

CREATE TABLE drivers (
    driver_id    TEXT PRIMARY KEY,
    vehicle_type TEXT NOT NULL,
    joined_on    TEXT NOT NULL
);
CREATE TABLE bookings (
    booking_id   TEXT PRIMARY KEY,
    booked_at    TEXT NOT NULL CHECK (booked_at = datetime(booked_at)),
    customer_id  TEXT NOT NULL,
    driver_id    TEXT REFERENCES drivers (driver_id),
    vehicle_type TEXT NOT NULL CHECK (vehicle_type IN ('Bike', 'Auto', 'Mini', 'Prime Sedan', 'Prime SUV')),
    pickup_zone  TEXT NOT NULL,
    drop_zone    TEXT NOT NULL,
    status       TEXT NOT NULL CHECK (status IN ('Completed', 'Cancelled by Customer', 'Cancelled by Driver', 'Driver Not Found')),
    distance_km  REAL CHECK (distance_km > 0 OR distance_km IS NULL)
);
CREATE TABLE payments (
    booking_id TEXT PRIMARY KEY REFERENCES bookings (booking_id),
    fare       INTEGER NOT NULL CHECK (fare > 0),
    method     TEXT NOT NULL
);
CREATE TABLE rejected_payments (booking_id TEXT, fare TEXT, method TEXT, why TEXT);
CREATE TABLE ratings (
    booking_id      TEXT PRIMARY KEY REFERENCES bookings (booking_id),
    driver_rating   REAL CHECK (driver_rating BETWEEN 1 AND 5),
    customer_rating REAL CHECK (customer_rating BETWEEN 1 AND 5)
);
CREATE TABLE cancellations (
    booking_id   TEXT PRIMARY KEY REFERENCES bookings (booking_id),
    cancelled_by TEXT NOT NULL CHECK (cancelled_by IN ('Customer', 'Driver')),
    reason       TEXT NOT NULL
);
