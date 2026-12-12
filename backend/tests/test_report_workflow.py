import unittest
import uuid
from graphs.main_graph import build_main_graph
from schemas.report import MarketReport
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres import PostgresSaver
from database.connection import DATABASE_URL


class TestReportWorkflow(unittest.TestCase):

    def test_complete_report_workflow(self):
        """Test a complete cryptocurrency report through the main graph"""

        with PostgresSaver.from_conn_string(DATABASE_URL) as checkpointer:
            checkpointer.setup()
            graph = build_main_graph(checkpointer)

            config = {
                "configurable": {
                    "thread_id": f"report-test-{uuid.uuid4()}"
                }
            }

            result = graph.invoke(
                {
                    "request": (
                        "Generate a 7-day cryptocurrency market report "
                        "for Bitcoin. Research its current price, historical "
                        "performance, and recent news."
                    ),
                    "messages": [
                        HumanMessage(
                            content=(
                                "Generate a 7-day cryptocurrency market report "
                                "for Bitcoin. Research its current price, historical "
                                "performance, and recent news."
                            )
                        )
                    ],
                    "status": "pending",
                },
                config=config,
            )

            self.assertEqual(result["intent"], "report")
            self.assertEqual(result["status"], "completed")
            self.assertIsInstance(result["final_report"], MarketReport)

            report = result["final_report"]

            self.assertTrue(report.metrics.sma)
            self.assertTrue(report.metrics.ema)
            self.assertTrue(report.metrics.rsi)
            self.assertTrue(report.metrics.macd)
            self.assertTrue(report.metrics.volatility)
            self.assertTrue(report.metrics.drawdown)

            print("\nReport generated successfully")
            print("Coin:", report.coin_name)
            print("Period:", report.period_days, "days")
            print("Current price:", report.metrics.current_price_usd)
            print("Price observations:", len(report.price_history))
            print("Volume observations:", len(report.volume_history))
            print("News articles:", len(report.news))
            print("Analysis confidence:", report.analysis.confidence)
            print("Data sources:", report.data_sources)
            print("Limitations:", report.limitations)
            print("\nMarket Metrics:")
            print(result["metrics"])
            print("\nTechnical Indicators:")
            print("SMA:", len(report.metrics.sma))
            print("EMA:", len(report.metrics.ema))
            print("RSI:", len(report.metrics.rsi))
            print("MACD:", len(report.metrics.macd))
            print("Volatility:", len(report.metrics.volatility))
            print("Drawdown:", len(report.metrics.drawdown))


if __name__ == "__main__":
    unittest.main()
