import unittest
from analytics.rsi import calculate_rsi


class TestRSI(unittest.TestCase):

    def setUp(self):
        self.price_history = [
            {"timestamp": "1", "price_usd": 10},
            {"timestamp": "2", "price_usd": 12},
            {"timestamp": "3", "price_usd": 11},
            {"timestamp": "4", "price_usd": 14},
            {"timestamp": "5", "price_usd": 13},
        ]

    def test_calculate_rsi(self):
        results = calculate_rsi(self.price_history, 3)

        self.assertEqual(len(results), 2)
        self.assertAlmostEqual(results[0]["rsi"], 83.33, places=2)
        self.assertAlmostEqual(results[1]["rsi"], 66.67, places=2)

    def test_timestamps_match_current_prices(self):
        results = calculate_rsi(self.price_history, 3)

        self.assertEqual(results[0]["timestamp"], "4")
        self.assertEqual(results[1]["timestamp"], "5")

    def test_history_shorter_than_window(self):
        results = calculate_rsi(self.price_history[:3], 3)

        self.assertEqual(results, [])

    def test_empty_history(self):
        results = calculate_rsi([], 3)

        self.assertEqual(results, [])

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            calculate_rsi(self.price_history, 0)

    def test_no_losses(self):
        price_history = [
            {"timestamp": "1", "price_usd": 10},
            {"timestamp": "2", "price_usd": 12},
            {"timestamp": "3", "price_usd": 14},
            {"timestamp": "4", "price_usd": 16},
        ]

        results = calculate_rsi(price_history, 3)

        self.assertEqual(results[0]["rsi"], 100.0)

    def test_no_gains(self):
        price_history = [
            {"timestamp": "1", "price_usd": 16},
            {"timestamp": "2", "price_usd": 14},
            {"timestamp": "3", "price_usd": 12},
            {"timestamp": "4", "price_usd": 10},
        ]

        results = calculate_rsi(price_history, 3)

        self.assertEqual(results[0]["rsi"], 0.0)

    def test_flat_prices(self):
        price_history = [
            {"timestamp": "1", "price_usd": 10},
            {"timestamp": "2", "price_usd": 10},
            {"timestamp": "3", "price_usd": 10},
            {"timestamp": "4", "price_usd": 10},
        ]

        results = calculate_rsi(price_history, 3)

        self.assertEqual(results[0]["rsi"], 100.0)


if __name__ == "__main__":
    unittest.main()
