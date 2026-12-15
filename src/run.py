"""Build the database, prove it is right, run the analysis.   Run:  python src/run.py

raw CSV -> staging -> clean tables -> v_rides -> checks -> one result table per question
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SQL, RAW, TABLES = ROOT / "sql", ROOT / "data" / "raw", ROOT / "reports" / "tables"


def build(db: str = ":memory:") -> sqlite3.Connection:
    con = sqlite3.connect(db)
    con.executescript((SQL / "01_schema.sql").read_text(encoding="utf-8"))
    for name in ("bookings", "payments", "ratings", "cancellations", "drivers"):
        pd.read_csv(RAW / f"{name}.csv", dtype=str, keep_default_na=False).to_sql(f"stg_{name}", con, if_exists="append", index=False)
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((SQL / "02_clean.sql").read_text(encoding="utf-8"))
    con.executescript((SQL / "03_views.sql").read_text(encoding="utf-8"))
    return con


def checks(con: sqlite3.Connection) -> pd.DataFrame:
    return pd.read_sql((SQL / "04_checks.sql").read_text(encoding="utf-8"), con)


def analysis(con: sqlite3.Connection) -> dict[str, pd.DataFrame]:
    return {f.stem: pd.read_sql(f.read_text(encoding="utf-8"), con) for f in sorted((SQL / "analysis").glob("*.sql"))}


def main() -> None:
    (ROOT / "ola.db").unlink(missing_ok=True)
    con = build(str(ROOT / "ola.db"))
    report = checks(con)
    print(report.to_string(index=False))
    if not report["ok"].all():
        sys.exit("A check failed, so no results were written.")
    TABLES.mkdir(parents=True, exist_ok=True)
    for name, df in analysis(con).items():
        df.to_csv(TABLES / f"{name}.csv", index=False)
        print(f"\n{name}\n{df.head(25).to_string(index=False)}")
    con.commit()


if __name__ == "__main__":
    main()
