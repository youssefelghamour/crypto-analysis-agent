import unittest
from analytics.drawdown import calculate_drawdown


class TestDrawdown(unittest.TestCase):
    def setUp(self):
        self.price_history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 110},
            {"timestamp": 3, "price_usd": 105},
            {"timestamp": 4, "price_usd": 99},
            {"timestamp": 5, "price_usd": 115},
            {"timestamp": 6, "price_usd": 110},
        ]

    def test_calculate_drawdown(self):
        result = calculate_drawdown(self.price_history)

        expected = [
            0,
            0,
            -4.5454545,
            -10,
            0,
            -4.3478261,
        ]

        self.assertEqual(len(result), len(expected))

        for item, expected_value in zip(result, expected):
            self.assertAlmostEqual(
                item["drawdown_pct"],
                expected_value,
            )

    def test_new_peak_resets_drawdown(self):
        result = calculate_drawdown(self.price_history)

        self.assertEqual(result[4]["drawdown_pct"], 0)

    def test_constant_prices(self):
        history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 100},
            {"timestamp": 3, "price_usd": 100},
        ]

        result = calculate_drawdown(history)

        self.assertTrue(
            all(item["drawdown_pct"] == 0 for item in result)
        )

    def test_empty_price_history(self):
        self.assertEqual(calculate_drawdown([]), [])

    def test_nonpositive_price(self):
        history = [
            {"timestamp": 1, "price_usd": 100},
            {"timestamp": 2, "price_usd": 0},
        ]

        with self.assertRaises(ValueError):
            calculate_drawdown(history)


if __name__ == "__main__":
    unittest.main()