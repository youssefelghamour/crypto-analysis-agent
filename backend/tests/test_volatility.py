import unittest
from analytics.volatility import calculate_volatility


class TestVolatility(unittest.TestCase):
    def setUp(self):
        self.price_history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 110},
            {"timestamp": 3, "price_usd": 99},
            {"timestamp": 4, "price_usd": 99},
        ]

    def test_calculate_volatility(self):
        result = calculate_volatility(
            self.price_history,
            window_size=2,
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(result[0]["timestamp"], 3)
        self.assertAlmostEqual(result[0]["volatility"], 14.1421356)

        self.assertEqual(result[1]["timestamp"], 4)
        self.assertAlmostEqual(result[1]["volatility"], 7.0710678)

    def test_constant_percentage_changes(self):
        history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 110},
            {"timestamp": 3, "price_usd": 121},
        ]

        result = calculate_volatility(history, window_size=2)

        self.assertAlmostEqual(result[0]["volatility"], 0)

    def test_insufficient_price_history(self):
        self.assertEqual(
            calculate_volatility(self.price_history[:2], window_size=2),
            [],
        )

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            calculate_volatility(self.price_history, window_size=0)

    def test_nonpositive_price(self):
        history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 0},
            {"timestamp": 3, "price_usd": 110},
        ]

        with self.assertRaises(ValueError):
            calculate_volatility(history, window_size=2)


if __name__ == "__main__":
    unittest.main()