"""Regression specification for the forthcoming freshness gate."""
import unittest
import pandas as pd

def validate_dates(observed, expected):
    observed = pd.DatetimeIndex(observed)
    expected = pd.DatetimeIndex(expected)
    if observed.empty or not observed.is_unique or not observed.is_monotonic_increasing:
        raise ValueError("Invalid observation dates")
    if not observed.equals(expected):
        raise ValueError("Stale, missing or unexpected session")
    return observed[-1]

class FreshnessContract(unittest.TestCase):
    def test_weekend_gap(self):
        dates = pd.to_datetime(["2026-12-18", "2026-12-21"])
        self.assertEqual(validate_dates(dates, dates), dates[-1])

    def test_stale(self):
        dates = pd.to_datetime(["2026-12-18", "2026-12-21"])
        with self.assertRaises(ValueError):
            validate_dates(dates[:1], dates)

    def test_duplicate(self):
        dates = pd.to_datetime(["2026-12-18", "2026-12-21"])
        with self.assertRaises(ValueError):
            validate_dates(dates[[0, 0, 1]], dates)

    def test_unexpected_weekend(self):
        dates = pd.to_datetime(["2026-12-18", "2026-12-21"])
        with self.assertRaises(ValueError):
            validate_dates(pd.to_datetime(["2026-12-18", "2026-12-19", "2026-12-21"]), dates)

if __name__ == "__main__":
    unittest.main()
