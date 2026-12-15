import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from run import analysis, build, checks  # noqa: E402


@pytest.fixture(scope="module")
def con():
    return build()


def test_every_check_passes(con):
    report = checks(con)
    assert report["ok"].all(), report.to_string()


def test_cleaning_handles_the_known_mess(con):
    one = lambda q: con.execute(q).fetchone()[0]
    assert one("SELECT COUNT(*) FROM stg_bookings") == 50_400 and one("SELECT COUNT(*) FROM bookings") == 50_000
    assert one("SELECT COUNT(*) FROM rejected_payments") == 40
    assert one("SELECT COUNT(DISTINCT status) FROM bookings") == 4
    assert one("SELECT COUNT(*) FROM bookings WHERE booked_at NOT LIKE '2025-%'") == 0


def test_a_fan_out_would_be_caught(con):
    """Join the raw, duplicated payments and revenue goes up. This is the bug the checks exist for."""
    naive = con.execute("""SELECT SUM(CAST(replace(replace(fare, '₹', ''), ',', '') AS INTEGER))
                           FROM bookings JOIN stg_payments USING (booking_id)""").fetchone()[0]
    assert naive > con.execute("SELECT SUM(fare) FROM v_rides").fetchone()[0]


def test_bad_rows_are_refused_by_the_schema(con):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO payments VALUES ('NOT-A-BOOKING', 100, 'UPI')")


def test_shares_add_up(con):
    result = analysis(con)
    for table in ("05_vehicle_performance", "09_customer_concentration"):
        assert result[table]["revenue_share_pct"].sum() == pytest.approx(100, abs=0.3)
