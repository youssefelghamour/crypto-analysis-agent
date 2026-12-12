
import unittest
import json
from unittest.mock import MagicMock, patch

from agents.analyst import analyst_node
from schemas.report import MarketMetrics


class TestAnalystNode(unittest.TestCase):

    def setUp(self):
        self.state = {
            "coin_id": "bitcoin",
            "coin_name": "Bitcoin",
            "coin_symbol": "btc",
            "period_days": 7,

            "market_data": {
                "status": True,
                "coin": {
                    "current_price": 90000.0,
                    "market_cap": 1_800_000_000_000,
                    "total_volume": 35_000_000_000,
                    "price_change_percentage_24h": 2.5,
                },
            },

            "historical_data": {
                "status": True,
                "prices": [],
                "volumes": [],
            },

            "news_data": [
                {
                    "title": "Bitcoin rises amid increased market demand",
                    "source": "Example News",
                    "url": "https://example.com/bitcoin",
                    "published_at": "2026-11-25T10:00:00Z",
                }
            ],

            "metrics": MarketMetrics(
                current_price_usd=90000.0,
                market_cap_usd=1_800_000_000_000,
                total_volume_24h_usd=35_000_000_000,
                price_change_24h_pct=2.5,
                period_change_pct=5.88,
                period_high_usd=90000.0,
                period_low_usd=85000.0,
                average_price_usd=87500.0,
                price_volatility_pct=1.2,
                average_volume_24h_usd=32_000_000_000,

                sma=[
                    {"timestamp": 1, "sma": 88000.0},
                    {"timestamp": 2, "sma": 89000.0},
                ],
                ema=[
                    {"timestamp": 1, "ema": 88500.0},
                    {"timestamp": 2, "ema": 89500.0},
                ],
                rsi=[
                    {"timestamp": 1, "rsi": 60.0},
                    {"timestamp": 2, "rsi": 65.0},
                ],
                macd=[
                    {
                        "timestamp": 1,
                        "macd": 100.0,
                        "signal": 80.0,
                        "histogram": 20.0,
                    },
                    {
                        "timestamp": 2,
                        "macd": 200.0,
                        "signal": 150.0,
                        "histogram": 50.0,
                    },
                ],
                volatility=[
                    {"timestamp": 1, "volatility": 1.2},
                    {"timestamp": 2, "volatility": 1.5},
                ],
                drawdown=[
                    {"timestamp": 1, "drawdown_pct": -2.0},
                    {"timestamp": 2, "drawdown_pct": -5.0},
                ],
            ),

            "validation_error": None,
            "market_error": None,
            "historical_error": None,
            "news_error": None,
        }

    @patch("agents.analyst.llm")
    def test_analyst_receives_compact_evidence(self, mock_llm):
        """Verify the Analyst receives summary metrics and indicator values"""

        mock_analyst = MagicMock()
        mock_analysis = MagicMock()

        mock_analysis.model_dump.return_value = {
            "summary": "Bitcoin shows positive momentum.",
            "outlook": "Cautiously positive.",
            "confidence": "medium",
        }

        mock_analyst.invoke.return_value = mock_analysis
        mock_llm.with_structured_output.return_value = mock_analyst

        result = analyst_node(self.state)

        # Verify the analysis is returned
        self.assertIn("analysis", result)

        # Inspect the evidence sent to the LLM
        messages = mock_analyst.invoke.call_args.args[0]
        evidence = json.loads(messages[1].content)
        metrics = evidence["metrics"]

        # Verify existing market metrics are preserved
        self.assertEqual(metrics["current_price_usd"], 90000.0)

        # Verify only the latest indicator observations are included
        self.assertEqual(metrics["sma"], {"timestamp": 2, "sma": 89000.0})
        self.assertEqual(metrics["ema"], {"timestamp": 2, "ema": 89500.0})
        self.assertEqual(metrics["rsi"], {"timestamp": 2, "rsi": 65.0})
        self.assertEqual(metrics["macd"]["histogram"], 50.0)
        self.assertEqual(metrics["volatility"]["volatility"], 1.5)

        # Verify current and maximum drawdown
        self.assertEqual(metrics["drawdown"]["current"]["drawdown_pct"], -5.0)
        self.assertEqual(metrics["drawdown"]["maximum"], -5.0)

        # Verify full time series remain unchanged in the original state
        self.assertEqual(len(self.state["metrics"].sma), 2)
        self.assertEqual(len(self.state["metrics"].macd), 2)

    """
    def test_analyst_generates_structured_analysis(self):
            ""Verify that the Analyst produces a valid MarketAnalysis Pydantic object
                This tests the result with an actual LLM call
            ""
    
            state = {
                "coin_id": "bitcoin",
                "coin_name": "Bitcoin",
                "coin_symbol": "btc",
                "period_days": 7,
    
                "market_data": {
                    "status": True,
                    "coin": {
                        "current_price": 90000.0,
                        "market_cap": 1_800_000_000_000,
                        "total_volume": 35_000_000_000,
                        "price_change_percentage_24h": 2.5,
                    },
                },
    
                "historical_data": {
                    "status": True,
                    "prices": [
                        {"timestamp": 1795000000000, "price": 85000.0},
                        {"timestamp": 1795086400000, "price": 87000.0},
                        {"timestamp": 1795172800000, "price": 88000.0},
                        {"timestamp": 1795259200000, "price": 90000.0},
                    ],
                    "volumes": [
                        {"timestamp": 1795000000000, "volume": 30_000_000_000},
                        {"timestamp": 1795086400000, "volume": 32_000_000_000},
                        {"timestamp": 1795172800000, "volume": 31_000_000_000},
                        {"timestamp": 1795259200000, "volume": 35_000_000_000},
                    ],
                },
    
                "news_data": [
                    {
                        "title": "Bitcoin rises amid increased market demand",
                        "source": "Example News",
                        "url": "https://example.com/bitcoin",
                        "published_at": "2026-11-25T10:00:00Z",
                    }
                ],
    
                "metrics": MarketMetrics(
                    current_price_usd=90000.0,
                    market_cap_usd=1_800_000_000_000,
                    total_volume_24h_usd=35_000_000_000,
                    price_change_24h_pct=2.5,
                    period_change_pct=5.88,
                    period_high_usd=90000.0,
                    period_low_usd=85000.0,
                    average_price_usd=87500.0,
                    price_volatility_pct=1.2,
                    average_volume_24h_usd=32_000_000_000,
                    sma=[{"timestamp": 1, "sma": 89000.0}],
                    ema=[{"timestamp": 1, "ema": 88500.0}],
                    rsi=[{"timestamp": 1, "rsi": 65.0}],
                    macd=[{
                        "timestamp": 1,
                        "macd": 200.0,
                        "signal": 150.0,
                        "histogram": 50.0,
                    }],
                    volatility=[{"timestamp": 1, "volatility": 1.5}],
                    drawdown=[
                        {"timestamp": 1, "drawdown_pct": -2.0},
                        {"timestamp": 2, "drawdown_pct": -5.0},
                    ],
                ),
    
                "validation_error": None,
                "market_error": None,
                "historical_error": None,
                "news_error": None,
            }
    
            result = analyst_node(state)
    
            self.assertIn("analysis", result)
    
            analysis = MarketAnalysis.model_validate(result["analysis"])
    
            self.assertTrue(analysis.summary)
            self.assertTrue(analysis.outlook)
            self.assertIn(analysis.confidence, ["low", "medium", "high"])
    
            print("\nGenerated analysis:")
            print(analysis.model_dump_json(indent=2))
    """


if __name__ == "__main__":
    unittest.main()
