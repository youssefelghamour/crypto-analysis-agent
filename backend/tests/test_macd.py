import unittest
from analytics.macd import calculate_macd


class TestMACD(unittest.TestCase):

    def setUp(self):
        self.price_history = [
            {"timestamp": i, "price_usd": price}
            for i, price in enumerate([10, 12, 11, 13, 12, 14])
        ]

    def test_calculate_macd(self):
        result = calculate_macd(
            self.price_history,
            fast_window=2,
            slow_window=3,
            signal_window=2
        )

        self.assertEqual(len(result), 3)

        self.assertEqual(result[0]["timestamp"], 3)
        self.assertAlmostEqual(result[0]["macd"], 1 / 3)
        self.assertAlmostEqual(result[0]["signal"], 1 / 6)
        self.assertAlmostEqual(result[0]["histogram"], 1 / 6)

        self.assertAlmostEqual(result[1]["macd"], 1 / 9)
        self.assertAlmostEqual(result[1]["signal"], 7 / 54)
        self.assertAlmostEqual(result[1]["histogram"], -1 / 54)

    def test_default_windows_warmup(self):
        # 33 prices are not enough to calculate the first signal value
        history = [
            {"timestamp": i, "price_usd": 100 + i}
            for i in range(33)
        ]

        self.assertEqual(calculate_macd(history), [])

        # The first complete MACD result is available at the 34th price
        history.append({"timestamp": 33, "price_usd": 133})

        result = calculate_macd(history)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["timestamp"], 33)

    def test_insufficient_price_history(self):
        self.assertEqual(
            calculate_macd(self.price_history[:2], 2, 3, 2),
            []
        )

    def test_invalid_window_sizes(self):
        invalid_windows = [
            (0, 3, 2),
            (2, 0, 2),
            (2, 3, 0),
            (-1, 3, 2)
        ]

        for windows in invalid_windows:
            with self.subTest(windows=windows):
                with self.assertRaises(ValueError):
                    calculate_macd(self.price_history, *windows)

    def test_fast_window_must_be_smaller(self):
        with self.assertRaises(ValueError):
            calculate_macd(self.price_history, 3, 2, 2)


if __name__ == "__main__":
    unittest.main()