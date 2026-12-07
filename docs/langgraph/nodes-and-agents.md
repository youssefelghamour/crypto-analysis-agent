# Nodes and Agents

This document describes the nodes that make up the main graph and its subgraphs, including their responsibilities, inputs, outputs, and the data passed between them.

## 1. Main Graph

### `planner_node`

**File:** `agents/planner.py`

**Purpose:** Classifies the user's latest request and selects the workflow.

**Input:**
- `request`: The latest user request.

**Logic:**
- Sends the request to the LLM with the `RouteDecision` structured output schema.
- Classifies it as either `discussion` or `report`.

**Output:**
```python
{
    "intent": decision.intent,
    "routing_reason": decision.reasoning
}
```

**Handoff:** The main graph uses `intent` to route execution to the discussion or report workflow.

### `discussion_node`

**File:** `graphs/main_graph.py`

**Purpose:** Connects the main graph to the discussion subgraph.

**Input:**
- `messages`: Existing conversation history.
- `intent`: The selected workflow.

**Logic:**
- Filters out tool-call messages and tool results from the conversation history.
- Removes large price and volume history arrays from previously stored report messages.
- Invokes the discussion subgraph with the filtered messages.
- Identifies the latest assistant response and tags it with the current intent.

**Output:**
```python
{
    "messages": returned_messages,
    "discussion_response": response_content,
    "status": "completed"
}
```

**Handoff:** The discussion response and updated messages are returned to the main graph, which then finishes execution.

### `append_report_message`

**File:** `graphs/main.py`

**Purpose:** Adds the completed report to the conversation messages.

**Input:**
- `final_report`: The `MarketReport` produced by the report workflow.
- `intent`: The selected workflow.

**Logic:**
- Converts the Pydantic report into a JSON string using `model_dump_json()`.
- Wraps it in an `AIMessage`.
- Adds the intent to the message's `additional_kwargs`.

**Output:**
```python
{
    "messages": [
        AIMessage(
            content=final_report.model_dump_json(),
            additional_kwargs={"intent": state["intent"]}
        )
    ]
}
```

If `final_report` is unavailable, the node returns an empty dictionary.

**Handoff:** The main graph finishes with the report stored in its conversation messages.

---

## 2. Discussion Subgraph

### `discussion_agent_node`

**File:** `agents/discussion.py`

**Purpose:** Generates conversational responses and decides when external data is needed.

**Input:**
- `messages`: Conversation history.

**Logic:**
- Sends the system prompt and conversation messages to the LLM.
- The LLM has access to the registered cryptocurrency and news tools.
- It either generates a response or requests tool execution.

**Output:**
```python
{
    "messages": [response]
}
```

**Handoff:** The `tools_condition` function checks the assistant response:
- If it contains tool calls, execution moves to `tools`.
- Otherwise, the discussion subgraph ends.

### `tools`

**Purpose:** Executes the tool calls requested by the discussion agent.

**Input:**
- The assistant message containing tool calls.

**Logic:**
- `ToolNode` executes the requested tools.
- Tool results are returned as `ToolMessage` objects.

**Output:**
- Tool result messages added to `messages`.

**Handoff:** Execution returns to `discussion_agent_node`, which processes the results and generates the next response or requests another tool.

---

## 3. Report Subgraph

### 3.1 Research Subgraph

#### `research_agent_node`

**File:** `agents/research_agent.py`

**Purpose:** Collects the evidence required to generate a market report.

**Input:**
- `messages`: Current conversation messages.
- The requested coin and analysis period are available through the conversation context.

**Logic:**
The LLM uses the available tools to:
1. Identify the cryptocurrency using `crypto_search_tool`.
2. Retrieve current market data using `crypto_data_tool`.
3. Retrieve historical prices and volumes using `crypto_history_tool`.
4. Retrieve recent news using `crypto_news_tool`.

It continues until research is complete or the available data cannot be retrieved.

**Output when requesting tool execution:**
```python
{
    "messages": [response],
    "research_agent_response": None
}
```

**Output when research is complete:**
```python
{
    "research_agent_response": str(response.content)
}
```

**Handoff:** The research graph checks the result:
- If the response contains tool calls, execution moves to `tools`.
- If `research_agent_response` is available, execution moves to `structurer`.

#### `tools`

**File:** `graphs/research.py`

**Purpose:** Executes research tool calls and handles historical data separately.

**Input:**
- The assistant message containing tool calls.

**Logic:**
- Executes the requested tools through `ToolNode`.
- For `crypto_history_tool`, extracts the full historical result from its `ToolMessage`.
- Stores the decoded historical data directly in `historical_data`.
- Replaces the original tool result with a short confirmation message to avoid carrying the large historical response through the conversation messages.

**Output:**
- Updated `messages`.
- `historical_data` when the historical tool was executed.

**Handoff:** Returns to `research_agent_node` to continue collecting evidence.

#### `research_structurer_node`

**File:** `agents/research_structurer.py`

**Purpose:** Converts the research agent's tool interactions into a validated `ResearchData` object.

**Input:**
- `messages`: Current request's tool-call messages and tool results.
- `research_agent_response`: The research agent's final response.

**Logic:**
- Finds the latest human message to isolate the current research cycle.
- Keeps only assistant tool-call messages and their corresponding tool results.
- Sends these messages and the final research response to the LLM.
- Uses `ResearchData` as the structured output schema.

**Output:**
```python
{
    "research_data": research_data
}
```

**Handoff:** Passes structured research results to `map_research_data`.

#### `map_research_data`

**File:** `graphs/research.py`

**Purpose:** Maps the structured research object into the shared `AnalysisState`.

**Input:**
- `research_data`: The `ResearchData` object.

**Logic:**
Extracts the individual fields from `research_data` and maps them to their corresponding state fields.

**Output:**
```python
{
    "coin_id": research_data.coin_id,
    "coin_name": research_data.coin_name,
    "coin_symbol": research_data.coin_symbol,
    "period_days": research_data.period_days,
    "market_data": research_data.market_data,
    "news_data": research_data.news_data,
    "validation_error": research_data.validation_error,
    "market_error": research_data.market_error,
    "historical_error": research_data.historical_error,
    "news_error": research_data.news_error
}
```

**Handoff:** The research subgraph finishes. The report workflow continues with `metrics_node`.

Note: `historical_data` is not mapped from `ResearchData`. It was already stored directly in the shared state by the research tools wrapper.

### 3.2 Metrics Node

#### `metrics_node`

**File:** `agents/metrics.py`

**Purpose:** Extracts current market indicators and calculates additional metrics using Python.

**Input:**
- `market_data`: Current market information received from the crypto_data_tool tool
- `historical_data`: Historical price and volume observations.

**Logic:**
- Extracts current price, market capitalization, 24-hour volume, and 24-hour price change.
- Calculates period change, highest price, lowest price, and average price.
- Calculates price volatility using the population standard deviation of consecutive percentage returns.
- Calculates average historical 24-hour volume.

**Output:**
```python
{
    "metrics": metrics
}
```

Where `metrics` is a `MarketMetrics` object.

**Handoff:** Passes the calculated metrics and existing research data to `analyst_node`.

### 3.3 Analyst Node

#### `analyst_node`

**File:** `agents/analyst.py`

**Purpose:** Interprets the collected research and calculated metrics to produce a structured market analysis.

**Input:**
- `coin_id`, `coin_name`, `coin_symbol`, `period_days`
- `market_data`
- `news_data`
- `metrics`
- Research error fields

**Logic:**
- Builds an evidence dictionary containing the cryptocurrency identity, market data, news, metrics, and data errors.
- Sends the evidence to the LLM.
- Uses `MarketAnalysis` as the structured output schema.

**Output:**
```python
{
    "analysis": analysis.model_dump()
}
```

**Handoff:** Passes the structured analysis and existing report data to `report_builder_node`.

### 3.4 Report Builder Node

#### `report_builder_node`

**File:** `agents/report_builder.py`

**Purpose:** Assembles and validates the final market report.

**Input:**
- Cryptocurrency identity and analysis period.
- `metrics`
- `analysis`
- `historical_data`
- `news_data`
- `news_provider`
- Research error fields

**Logic:**
1. Converts metrics and analysis dictionaries into their corresponding Pydantic models when necessary.
2. Converts historical price observations into `PricePoint` objects.
3. Converts historical volume observations into `VolumePoint` objects.
4. Normalizes news articles into `NewsArticle` objects.
5. Collects research errors and identifies missing data.
6. Builds the final `MarketReport`.

**Output:**
```python
{
    "final_report": report,
    "status": "completed"
}
```

**Handoff:** The report subgraph finishes and returns the final report to the main graph. The main graph then executes `append_report_message`.

---

## 4. Pydantic Schemas

The schemas define the structured data exchanged between LLM nodes, Python nodes, and the final report.

### `RouteDecision`

**File:** `schemas/routing.py`

Structured output used by the planner.

| Field | Type | Description |
|---|---|---|
| `intent` | `Literal["discussion", "report"]` | Selected workflow |
| `reasoning` | `str` | Explanation for the routing decision |

### `ResearchData`

**File:** `schemas/research.py`

Structured output produced by the research structurer.

| Field | Type | Description |
|---|---|---|
| `coin_id` | `str` | CoinGecko cryptocurrency ID |
| `coin_name` | `str` | Cryptocurrency name |
| `coin_symbol` | `str` | Cryptocurrency symbol |
| `period_days` | `int` | Requested analysis period |
| `market_data` | `dict \| None` | Current market data |
| `news_data` | `list[dict]` | Retrieved news articles |
| `news_provider` | `str \| None` | News provider |
| `validation_error` | `str \| None` | Cryptocurrency identification error |
| `market_error` | `str \| None` | Market data retrieval error |
| `historical_error` | `str \| None` | Historical data retrieval error |

Historical data is stored separately in `AnalysisState.historical_data` by the research tools wrapper. `news_error` is also a separate state field and is not part of this schema.

### `MarketMetrics`

**File:** `schemas/report.py`

Output produced by the metrics node.

| Field | Type | Description |
|---|---|---|
| `current_price_usd` | `float \| None` | Current price |
| `market_cap_usd` | `float \| None` | Market capitalization |
| `total_volume_24h_usd` | `float \| None` | Current 24-hour trading volume |
| `price_change_24h_pct` | `float \| None` | 24-hour price change |
| `period_change_pct` | `float \| None` | Price change over the requested period |
| `period_high_usd` | `float \| None` | Highest price during the period |
| `period_low_usd` | `float \| None` | Lowest price during the period |
| `average_price_usd` | `float \| None` | Average historical price |
| `price_volatility_pct` | `float \| None` | Standard deviation of percentage returns |
| `average_volume_24h_usd` | `float \| None` | Average historical 24-hour volume |

### `MarketAnalysis`

**File:** `schemas/report.py`

Structured output produced by the analyst node.

| Field | Type | Description |
|---|---|---|
| `summary` | `str` | Overall market summary |
| `key_findings` | `list[str]` | Main findings |
| `risks` | `list[str]` | Identified market risks |
| `outlook` | `str` | Market outlook |
| `confidence` | `Literal["low", "medium", "high"]` | Analysis confidence |
| `confidence_reason` | `str` | Explanation of the confidence level |

### `MarketReport`

**File:** `schemas/report.py`

Final structured output produced by the report builder.

| Field | Type | Description |
|---|---|---|
| `coin_id` | `str` | CoinGecko cryptocurrency ID |
| `coin_name` | `str` | Cryptocurrency name |
| `coin_symbol` | `str` | Cryptocurrency symbol |
| `period_days` | `int` | Analysis period |
| `generated_at` | `datetime` | Report generation time |
| `metrics` | `MarketMetrics` | Calculated market metrics |
| `price_history` | `list[PricePoint]` | Historical price observations |
| `volume_history` | `list[VolumePoint]` | Historical volume observations |
| `news` | `list[NewsArticle]` | Normalized news articles |
| `analysis` | `MarketAnalysis` | LLM-generated market analysis |
| `data_sources` | `list[str]` | Sources used to collect data |
| `news_provider` | `str \| None` | News provider |
| `limitations` | `list[str]` | Errors and unavailable data |

### Supporting Models

**`PricePoint`**

| Field | Type |
|---|---|
| `timestamp` | `datetime` |
| `price_usd` | `float` |

**`VolumePoint`**

| Field | Type |
|---|---|
| `timestamp` | `datetime` |
| `volume_usd` | `float` |

**`NewsArticle`**

| Field | Type |
|---|---|
| `title` | `str` |
| `source` | `str \| None` |
| `url` | `str` |
| `published_at` | `datetime \| None` |

---

## 5. Data Handoff Summary

| Node | Reads | Produces |
|---|---|---|
| `planner_node` | `request` | `intent`, `routing_reason` |
| `discussion_agent_node` | `messages` | `messages` |
| `research_agent_node` | `messages` | Tool calls or `research_agent_response` |
| Research `tools` | Tool calls | Tool results, `historical_data` |
| `research_structurer_node` | Tool interactions, `research_agent_response` | `research_data` |
| `map_research_data` | `research_data` | Coin identity, market data, news, errors |
| `metrics_node` | `market_data`, `historical_data` | `metrics` |
| `analyst_node` | Research data, `metrics`, errors | `analysis` |
| `report_builder_node` | Research data, `metrics`, `analysis` | `final_report`, `status` |
| `append_report_message` | `final_report`, `intent` | Report `AIMessage` in `messages` |

Each node returns only the state fields it updates. LangGraph merges those updates into the shared state, using the configured reducer for each field. The `messages` field uses `add_messages`; other fields use the default replacement behavior.

```mermaid
flowchart TD
    A["research_agent_node

    INPUT: request, messages

    
    OUTPUT:
    - messages: AIMessage (tool calls or final response)
    - research_agent_response: str (when research is complete)"]

    B["execute_research_tools
    
    INPUT: messages containing tool calls
    
    OUTPUT:
    - messages: ToolMessage results
    - historical_data: dict (when crypto_history_tool runs)"]

    C["research_structurer_node
    
    INPUT:
    - messages: tool calls and tool results
    - research_agent_response: str
    
    OUTPUT:
    - research_data: ResearchData"]

    D["map_research_data
    
    INPUT:
    - research_data: ResearchData
    
    OUTPUT: updates AnalysisState
    - coin_id, coin_name, coin_symbol
    - period_days
    - market_data, news_data
    - validation_error, market_error
    - historical_error"]

    E["metrics_node
    
    INPUT:
    - market_data
    - historical_data
    
    OUTPUT:
    - metrics: MarketMetrics"]

    F["analyst_node
    
    INPUT:
    - coin identity and period
    - market_data, news_data
    - metrics
    - data error fields
    
    OUTPUT:
    - analysis: dict (MarketAnalysis)"]

    G["report_builder_node
    
    INPUT:
    - coin identity and period
    - metrics, historical_data
    - news_data, analysis
    - data sources and errors
    
    OUTPUT:
    - final_report: MarketReport
    - status: completed"]

    H["append_report_message
    
    INPUT:
    - final_report: MarketReport
    
    OUTPUT:
    - messages: AIMessage containing serialized report JSON"]

    A --> B
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```