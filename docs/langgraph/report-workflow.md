# Report Workflow

The report workflow generates a structured cryptocurrency market report. Unlike the discussion workflow, it collects research evidence, calculates metrics, generates an analysis, and assembles everything into a `MarketReport` object.

## 1. Main graph routing

When the planner selects the `report` intent, the main graph routes execution to the report subgraph.

The report subgraph runs four nodes sequentially:

```mermaid
flowchart TD
    START([START]) --> RESEARCH[Research Subgraph]
    RESEARCH --> METRICS[Metrics Node]
    METRICS --> ANALYST[Analyst Node]
    ANALYST --> BUILDER[Report Builder]
    BUILDER --> END([END])
```

## 2. Collect research data

The research subgraph collects the evidence needed to generate the report.

The `research_agent` uses the available tools to:

1. Identify the requested cryptocurrency and verify its identity.
2. Retrieve current market data.
3. Retrieve historical price and volume data for the requested period.
4. Retrieve recent cryptocurrency news.

The agent can call multiple tools. After each tool execution, the results are returned to the agent so it can decide what to retrieve next.

The research workflow also handles historical data differently from the other tool results: the full historical response is stored directly in `AnalysisState.historical_data`, while the tool receives a short confirmation message. This avoids sending the entire time series back into the agent's conversation context.

Once the agent finishes collecting evidence, the `research_structurer` converts the current request's tool interactions and the agent's final response into a structured `ResearchData` object.

The research subgraph then maps the structured research fields into the main `AnalysisState`, making the collected data available to the remaining nodes.

## 3. Calculate market metrics

The `metrics_node` uses the collected market and historical data to create a `MarketMetrics` object.

It extracts current market values from `market_data` and calculates additional metrics from historical observations:

- Period price change
- Period high and low
- Average price
- Price volatility
- Average 24-hour volume

The resulting object is stored in `AnalysisState.metrics`. The original research data remains available in the state.

These calculations are performed in Python rather than delegated to the LLM.

## 4. Generate market analysis

The `analyst_node` receives the collected evidence and calculated metrics.

It builds an evidence object containing:

- Cryptocurrency identity and analysis period
- Current market data
- News articles
- Calculated metrics
- Errors encountered during data collection

The LLM analyzes this evidence and returns a structured `MarketAnalysis` object containing:

- Summary
- Key findings
- Risks
- Outlook
- Confidence level and reason

The result is stored in `AnalysisState.analysis`.

## 5. Assemble the final report

The `report_builder_node` combines the research data, calculated metrics, and generated analysis into a `MarketReport` object.

It also:

- Converts historical price and volume observations into their corresponding Pydantic models.
- Normalizes news articles and their timestamps.
- Records available data sources.
- Collects research errors and identifies missing data as report limitations.
- Sets the report generation timestamp.

The resulting `MarketReport` is stored in `AnalysisState.final_report`, and the workflow status is set to `completed`.

## 6. Add the report to conversation messages

After the report subgraph finishes, execution returns to the main graph and reaches `append_report_message`.

This node serializes `final_report` into JSON and creates an `AIMessage` containing that JSON. It also adds the report intent to the message's `additional_kwargs`.

This step is necessary because the report workflow's nodes update the shared `AnalysisState` fields, but do not append the final report to `messages`.

The discussion workflow works differently: its agent directly returns assistant messages through the `messages` field. The report workflow therefore needs this final node to make the generated report part of the conversation history.

The main graph then reaches `END`.