from pathlib import Path

import pandas as pd

from etl.load_expenses import clean

SAMPLE = Path(__file__).parents[1] / "data" / "expenses_sample.csv"


def test_sample_file():
    good, bad = clean(pd.read_csv(SAMPLE, dtype=str))
    assert len(good) == 8
    assert [r["reason"] for r in bad] == ["duplicate txn_id", "bad date", "bad amount"]
    assert str(good[1]["amount"]) == "1250.50"
    assert good[2]["payment_mode"] == "UPI"
