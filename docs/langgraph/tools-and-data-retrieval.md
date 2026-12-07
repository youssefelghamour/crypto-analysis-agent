# Tools and Data Retrieval

The agents use tools to retrieve cryptocurrency market data, historical data, and recent news. The tools are registered in `tools/__init__.py` and made available to the LLMs through `bind_tools()`.

## 1. Available Tools

### `crypto_list_tool`

Retrieves a list of available cryptocurrencies from CoinGecko.

**Input**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `limit` | int | `10` | Maximum number of coins returned |

**Output**

A JSON string containing `status` and `coins`. Each coin contains its `id`, `symbol`, and `name`.

### `crypto_search_tool`

Searches for a cryptocurrency by name, symbol, or CoinGecko ID. It returns up to 10 matching coins.

**Input**

| Parameter | Type | Description |
|---|---|---|
| `query` | str | Search term |

**Output**

A JSON string containing `status`, `query`, and `coins`. Each coin contains its `id`, `symbol`, and `name`.

The returned `id` is used by the market data and historical data tools.

### `crypto_data_tool`

Retrieves current market information for a specific cryptocurrency from CoinGecko.

**Input**

| Parameter | Type | Description |
|---|---|---|
| `coin_id` | str | CoinGecko ID of the cryptocurrency |

**Output**

A JSON string containing `status` and `coin`, which holds the market data returned by CoinGecko, including available price, market capitalization, volume, and price-change information.

### `crypto_history_tool`

Retrieves historical price and trading volume data from CoinGecko.

**Input**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `coin_id` | str | — | CoinGecko ID |
| `days` | int | `7` | Historical period: 1, 7, 14, or 30 days |

**Output**

A JSON string containing:

- `coin_id`, `currency`, and `period_days`
- `prices`: a list of timestamp and price observations
- `volumes`: a list of timestamp and trading volume observations
- `statistics`: starting price, latest price, price change, percentage change, highest price, and lowest price

### `crypto_news_tool`

Retrieves recent cryptocurrency news, using GDELT as the primary provider and Google News RSS as a fallback.

**Input**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `query` | str | — | News search query |
| `max_items` | int | `10` | Maximum number of articles |

**Output**

A JSON string containing `status`, `provider`, `query`, and `articles`. Each article contains its title, URL, source, and publication date.

GDELT is used by default. Google News RSS is used as a fallback when GDELT returns HTTP 429 or a server error (5xx).

## 2. Tool Execution

The LLM does not execute tools directly. It generates tool calls, which are executed by LangGraph's `ToolNode`.

1. The LLM receives the available tool definitions through `bind_tools()`.
2. When external data is needed, it returns an AIMessage containing tool calls.
3. `ToolNode` executes the requested tools.
4. The results are returned as `ToolMessage` objects and added to the graph's messages.
5. The LLM receives the results and can either request more tools or generate its response.

The discussion graph uses `ToolNode` directly. The research graph uses a wrapper around `ToolNode` to handle historical data before returning the tool results.

## 3. Historical Data Handling

The research graph handles `crypto_history_tool` differently because its response contains potentially large time-series data for prices and volumes.

When the tool executes:

1. The wrapper receives the historical data as a JSON string.
2. It decodes the JSON and stores the complete result in `AnalysisState.historical_data`.
3. It replaces the original tool result with a shorter `ToolMessage` stating that historical data was retrieved successfully, and instructing the LLM through the system prompt to consider this confirmation message as a correct tool result to avoid calling the tool indefinitely.
4. The research agent continues with the shorter message, while the complete historical data remains available in the shared state.

This keeps the full time series out of the agent's message history while allowing later nodes to use it for calculations and report generation.

## 4. Error Handling

The tools return JSON strings with `status: false` and an `error` message when a request fails, data is unavailable, or a response cannot be processed.

These results are returned to the LLM as tool messages. In the report workflow, the research structurer extracts the relevant errors into `ResearchData`, and the report workflow uses them to identify limitations in the final report.