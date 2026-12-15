"""Create the raw ride-booking tables.   Run:  python src/generate_data.py

Ola does not publish booking-level data, so this project uses SYNTHETIC data.
The patterns (rush hours, longer airport trips at night, vehicle mix) are
assumptions written below, and the usual export mess is added on purpose:
duplicate rows, mixed-case statuses, two date formats, fares stored as text.
The seed is fixed, so every run produces the same files.
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SEED, N = 2507, 50_000
rng = np.random.default_rng(SEED)

# vehicle: (share of demand, base fare, per km, average rating, chance a driver is found)
VEHICLES = {
    "Bike": (0.22, 20, 7, 4.25, 0.93), "Auto": (0.30, 30, 11, 4.10, 0.90), "Mini": (0.22, 50, 13, 4.20, 0.88),
    "Prime Sedan": (0.17, 70, 16, 4.40, 0.87), "Prime SUV": (0.09, 100, 22, 4.45, 0.84),
}
# zone: (share of pickups, km from the city centre)
ZONES = {
    "Vijay Nagar": (0.20, 5), "Palasia": (0.15, 2), "Rajwada": (0.14, 1), "Railway Station": (0.12, 1.5),
    "Bhawarkuan": (0.12, 4), "Super Corridor": (0.09, 11), "Airport": (0.08, 9), "Rau": (0.06, 13), "Sudama Nagar": (0.04, 5),
}
WEEKDAY = np.array([1, .6, .4, .4, .8, 1.6, 3, 5.5, 9, 9.5, 6.5, 5, 5, 5, 4.8, 5.2, 6.5, 9, 10.5, 9.5, 7, 5, 3.5, 2])
WEEKEND = np.array([2.6, 1.8, 1, .6, .7, 1.2, 2, 3, 4.5, 6, 7, 7.5, 7.5, 7, 6.8, 7, 7.5, 8, 9, 9.5, 9, 8, 6.5, 4.5])
CANCEL = {
    "Customer": (["Driver too far away", "Change of plans", "Driver asked to cancel", "Wrong pickup address", "Fare too high"], [.32, .24, .20, .14, .10]),
    "Driver": (["Customer not reachable", "Pickup too far", "Vehicle issue", "Personal reason", "Too many passengers"], [.34, .29, .15, .14, .08]),
}


def pick(table: dict, size: int) -> np.ndarray:
    p = np.array([v[0] for v in table.values()])
    return rng.choice(list(table), size, p=p / p.sum())


def main() -> None:
    days = pd.date_range("2025-01-01", "2025-12-31")
    month_lift = np.array([.92, .94, 1, 1, 1.02, .96, .95, .97, 1.02, 1.12, 1.10, 1.08])
    w = month_lift[days.month - 1] * np.where(days.dayofweek >= 5, 1.12, 1.0)
    day = days[rng.choice(len(days), N, p=w / w.sum())]
    weekend = day.dayofweek >= 5
    hour = np.where(weekend, rng.choice(24, N, p=WEEKEND / WEEKEND.sum()), rng.choice(24, N, p=WEEKDAY / WEEKDAY.sum()))
    booked = day + pd.to_timedelta(hour * 3600 + rng.integers(0, 3600, N), unit="s")

    vehicle, pickup, drop = pick(VEHICLES, N), pick(ZONES, N), pick(ZONES, N)
    night = (hour < 6) | (hour >= 22)
    airport = rng.random(N) < np.where(night, .35, .04)        # late and early trips are often airport runs
    drop = np.where(airport & (pickup != "Airport"), "Airport", drop)
    centre = {k: v[1] for k, v in ZONES.items()}
    spread = np.abs(pd.Series(pickup).map(centre).to_numpy() - pd.Series(drop).map(centre).to_numpy())
    distance = np.clip(spread * .9 + rng.gamma(2.2, 1.5, N) + 1, 1, 40).round(1)

    col = lambda i: pd.Series(vehicle).map({k: v[i] for k, v in VEHICLES.items()}).to_numpy()
    peak = np.isin(hour, [8, 9, 17, 18, 19]) & ~weekend
    surge = np.where(peak, rng.uniform(1, 1.35, N), np.where(night, rng.uniform(1, 1.2, N), 1.0))
    fare = np.round((col(1) + col(2) * distance) * surge * rng.normal(1, .04, N))

    found = rng.random(N) < col(4) - np.where(peak, .07, 0)
    u = rng.random(N)
    by_customer, by_driver = found & (u < .10), found & (u >= .10) & (u < np.where(peak, .26, .20))
    status = np.select([~found, by_customer, by_driver], ["Driver Not Found", "Cancelled by Customer", "Cancelled by Driver"], "Completed")
    done = status == "Completed"

    bid = np.array([f"OLA{i:07d}" for i in range(1, N + 1)])
    drivers = pd.DataFrame({"driver_id": [f"D{i:04d}" for i in range(1, 901)]})
    drivers["vehicle_type"] = pick(VEHICLES, len(drivers))
    drivers["joined_on"] = rng.choice(pd.date_range("2021-01-01", "2024-12-31").strftime("%Y-%m-%d"), len(drivers))
    pools = {v: g.to_numpy() for v, g in drivers.groupby("vehicle_type")["driver_id"]}
    driver = np.array([rng.choice(pools[v]) if f else "" for v, f in zip(vehicle, found)])

    habit = rng.gamma(.7, 1, 12_000)        # a few customers ride often, most ride rarely
    bookings = pd.DataFrame({
        "booking_id": bid, "booked_at": booked.strftime("%Y-%m-%d %H:%M:%S"),
        "customer_id": [f"C{i:05d}" for i in rng.choice(np.arange(1, 12_001), N, p=habit / habit.sum())],
        "driver_id": driver, "vehicle_type": vehicle, "pickup_zone": pickup, "drop_zone": drop,
        "status": status, "distance_km": np.where(done, distance, np.nan),
    }).sort_values("booked_at", ignore_index=True)

    payments = pd.DataFrame({
        "booking_id": bid[done], "fare": fare[done].astype(int),
        "method": rng.choice(["UPI", "Cash", "Ola Money", "Card"], done.sum(), p=[.52, .30, .11, .07]),
    })
    rated = done & (rng.random(N) < .82)
    ratings = pd.DataFrame({
        "booking_id": bid[rated], "driver_rating": np.clip(rng.normal(col(3)[rated], .45), 1, 5).round(1),
        "customer_rating": np.clip(rng.normal(4.4, .4, rated.sum()), 1, 5).round(1),
    })
    cancelled = []
    for who, mask in (("Customer", by_customer), ("Driver", by_driver)):
        reasons, p = CANCEL[who]
        cancelled.append(pd.DataFrame({"booking_id": bid[mask], "cancelled_by": who, "reason": rng.choice(reasons, mask.sum(), p=p)}))
    cancellations = pd.concat(cancelled, ignore_index=True)

    # ---- the mess -------------------------------------------------------------
    i = rng.choice(N, int(N * .06), replace=False)
    bookings.loc[i, "status"] = [s.upper() if k % 2 else f" {s.lower()} " for k, s in enumerate(bookings.loc[i, "status"])]
    i = rng.choice(N, int(N * .05), replace=False)
    bookings.loc[i, "booked_at"] = pd.to_datetime(bookings.loc[i, "booked_at"]).dt.strftime("%d/%m/%Y %H:%M")
    i = rng.choice(N, int(N * .04), replace=False)
    bookings.loc[i, "vehicle_type"] = bookings.loc[i, "vehicle_type"].str.lower()
    payments["fare"] = [f"₹{f:,}" if r < .10 else str(f) for f, r in zip(payments["fare"], rng.random(len(payments)))]
    bookings = pd.concat([bookings, bookings.sample(400, random_state=SEED)], ignore_index=True)     # re-exported rows
    payments = pd.concat([payments, payments.sample(250, random_state=SEED)], ignore_index=True)     # double-posted payments
    orphans = pd.DataFrame({"booking_id": [f"TEST{i:05d}" for i in range(40)], "fare": "1", "method": "UPI"})
    payments = pd.concat([payments, orphans], ignore_index=True)                                     # test transactions

    RAW.mkdir(parents=True, exist_ok=True)
    for name, df in dict(bookings=bookings, payments=payments, ratings=ratings, cancellations=cancellations, drivers=drivers).items():
        df.to_csv(RAW / f"{name}.csv", index=False)
        print(f"{name:14}{len(df):>7,} rows")


if __name__ == "__main__":
    main()
