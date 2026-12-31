"""Clean an expense CSV and load it into SQL Server."""
import argparse
import os
from datetime import datetime
from decimal import Decimal, InvalidOperation

import pandas as pd

COLUMNS = ["txn_id", "expense_date", "employee", "category", "merchant", "payment_mode", "amount"]
MODES = {"upi": "UPI", "cash": "Cash", "card": "Card", "bank transfer": "Bank Transfer"}


def parse_date(text):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            pass
    return None


def parse_amount(text):
    try:
        value = Decimal(text.replace(",", "").replace("₹", "").strip())
    except InvalidOperation:
        return None
    return value if value.is_finite() and value > 0 else None


def clean(frame):
    """Return (valid_rows, rejected_rows); each rejected row has a reason."""
    good, bad, seen = [], [], set()
    for raw in frame.fillna("").to_dict("records"):
        row = {c: str(raw[c]).strip() for c in COLUMNS}
        date = parse_date(row["expense_date"])
        amount = parse_amount(row["amount"])
        mode = MODES.get(row["payment_mode"].lower())
        if not all(row.values()):
            reason = "missing value"
        elif date is None:
            reason = "bad date"
        elif amount is None:
            reason = "bad amount"
        elif mode is None:
            reason = "unknown payment mode"
        elif row["txn_id"] in seen:
            reason = "duplicate txn_id"
        else:
            seen.add(row["txn_id"])
            good.append({**row, "expense_date": date, "amount": amount, "payment_mode": mode})
            continue
        bad.append({**row, "reason": reason})
    return good, bad


def load(rows, connection_string):
    import pyodbc

    connection = pyodbc.connect(connection_string)  # autocommit is off
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM dbo.StagingExpense")
        cursor.executemany(
            "INSERT INTO dbo.StagingExpense (TxnId, ExpenseDate, Employee, Category, Merchant, PaymentMode, Amount) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            [tuple(row[c] for c in COLUMNS) for row in rows],
        )
        cursor.execute("EXEC dbo.usp_LoadExpenses")
        connection.commit()
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path")
    parser.add_argument("--dry-run", action="store_true", help="clean only, no database")
    args = parser.parse_args()

    frame = pd.read_csv(args.csv_path, dtype=str, encoding="utf-8-sig")
    good, bad = clean(frame)
    print(f"valid: {len(good)}  rejected: {len(bad)}")
    for row in bad:
        print(f"  {row['txn_id']}: {row['reason']}")

    if not args.dry_run and good:
        load(good, os.environ["SQLSERVER_CONN"])
        print("loaded into SQL Server")


if __name__ == "__main__":
    main()
