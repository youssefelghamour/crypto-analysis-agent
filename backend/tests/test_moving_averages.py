"""Tests moving_averages"""
import unittest
from analytics.moving_averages import calculate_sma, calculate_ema


class TestMovingAverages(unittest.TestCase):

    def setUp(self):
        self.price_history = [
            {"timestamp": "2026-12-01T00:00:00Z", "price_usd": 10},
            {"timestamp": "2026-12-01T01:00:00Z", "price_usd": 20},
            {"timestamp": "2026-12-01T02:00:00Z", "price_usd": 30},
            {"timestamp": "2026-12-01T03:00:00Z", "price_usd": 40},
            {"timestamp": "2026-12-01T04:00:00Z", "price_usd": 50},
        ]

    def test_sma_calculation(self):
        results = calculate_sma(self.price_history, window_size=3)
        self.assertEqual([point["sma"] for point in results], [20, 30, 40])

    def test_ema_calculation(self):
        results = calculate_ema(self.price_history, window_size=3)
        self.assertEqual([point["ema"] for point in results], [20, 30, 40])

    def test_sma_timestamps(self):
        results = calculate_sma(self.price_history, window_size=3)
        self.assertEqual([point["timestamp"] for point in results], [
            "2026-12-01T02:00:00Z",
            "2026-12-01T03:00:00Z",
            "2026-12-01T04:00:00Z",
        ])

    def test_ema_timestamps(self):
        results = calculate_ema(self.price_history, window_size=3)
        self.assertEqual([point["timestamp"] for point in results], [
            "2026-12-01T02:00:00Z",
            "2026-12-01T03:00:00Z",
            "2026-12-01T04:00:00Z",
        ])

    def test_window_larger_than_history(self):
        self.assertEqual(calculate_sma(self.price_history, window_size=10), [])
        self.assertEqual(calculate_ema(self.price_history, window_size=10), [])

    def test_empty_history(self):
        self.assertEqual(calculate_sma([], window_size=3), [])
        self.assertEqual(calculate_ema([], window_size=3), [])

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            calculate_sma(self.price_history, window_size=0)

        with self.assertRaises(ValueError):
            calculate_ema(self.price_history, window_size=0)


if __name__ == "__main__":
    unittest.main()
