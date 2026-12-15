"""Write the star schema that the Power BI report loads.   Run:  python src/export_powerbi.py"""
import pandas as pd

from run import ROOT, build

OUT = ROOT / "powerbi" / "data"


def main() -> None:
    con = build()
    OUT.mkdir(parents=True, exist_ok=True)
    fact = pd.read_sql("""SELECT booking_id, ride_date, hour, vehicle_type, pickup_zone, drop_zone, status, is_completed,
                                 distance_km, fare, payment_method, driver_rating, cancelled_by, cancel_reason
                          FROM v_rides ORDER BY booked_at""", con)
    fact["fare"] = fact["fare"].astype("Int64")
    days = pd.DataFrame({"ride_date": pd.date_range("2025-01-01", "2025-12-31")})
    d = days["ride_date"].dt
    days = days.assign(month_no=d.month, month=d.strftime("%b"), quarter="Q" + d.quarter.astype(str), weekday_no=d.dayofweek + 1,
                       weekday=d.strftime("%a"), day_type=["Weekend" if x >= 5 else "Weekday" for x in d.dayofweek])
    hours = pd.DataFrame({"hour": range(24), "label": [f"{h:02d}:00" for h in range(24)],
                          "part_of_day": ["Night"] * 6 + ["Morning"] * 6 + ["Afternoon"] * 5 + ["Evening"] * 5 + ["Night"] * 2})
    vehicles = pd.DataFrame({"vehicle_type": ["Bike", "Auto", "Mini", "Prime Sedan", "Prime SUV"], "sort_order": range(1, 6),
                             "segment": ["Two-wheeler", "Three-wheeler", "Economy car", "Premium car", "Premium car"]})
    for name, df in dict(fact_rides=fact, dim_date=days, dim_hour=hours, dim_vehicle=vehicles).items():
        df.to_csv(OUT / f"{name}.csv", index=False, date_format="%Y-%m-%d")
        print(f"{name:12}{len(df):>7,} rows")


if __name__ == "__main__":
    main()
