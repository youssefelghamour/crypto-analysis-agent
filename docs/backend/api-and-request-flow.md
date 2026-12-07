# API and Request Flow

## Overview

The FastAPI application exposes endpoints for interacting with the AI agent, retrieving market data, managing conversations, and accessing generated reports.

The endpoints are divided between `api.py` and two routers:

- `api.py`: Agent interaction and market data endpoints
- `routers/conversations.py`: Conversation retrieval, listing, and deletion
- `routers/reports.py`: Generated report retrieval and listing

## Application Initialization

When the FastAPI application starts, its lifespan function initializes the PostgreSQL checkpointer.

`PostgresSaver` connects to the database using `DATABASE_URL` and sets up the checkpoint tables. The checkpointer is then used to build the main LangGraph workflow.

Both are stored in the application state:

- `app.state.checkpointer`: Used to manage LangGraph checkpoints
- `app.state.agent`: The compiled main graph used to process user requests

The conversation and report routers are registered with the FastAPI application.

---

## Agent Endpoint

### `POST /agent`

This endpoint receives a user message, invokes the main LangGraph workflow, and persists the resulting conversation metadata and generated report when applicable.

**Request body**

| Field | Type | Description |
|---|---|---|
| `message` | string | The user's prompt |
| `user_id` | string | Identifies the user associated with the conversation |
| `thread_id` | string or null | Existing conversation thread ID, or null to start a new conversation |

Both `message` and `user_id` must contain at least one character.

### Request Processing

1. **Resolve the conversation thread**

    `resolve_thread_id()` checks whether the supplied thread ID by the frontend belongs to the requesting user.

    - If the conversation exists and belongs to the user, its thread ID is reused.
    - If no thread ID is supplied, a new UUID is generated.
    - If the supplied thread ID belongs to another user, the function returns `None`, resulting in a `404` response. This only allows a user to access their own conversations.

    The function also returns `is_new`, indicating whether a new conversation must be created in the database.

2. **Invoke the main LangGraph workflow**

    The user's message is converted into a `HumanMessage` and passed to the compiled graph along with the original prompt in the `request` state field.

    The graph is invoked using the resolved thread ID:

    ```python
    result = app.state.agent.invoke(
        {
            "request": request.message,
            "messages": [HumanMessage(content=request.message)],
        },
        config={"configurable": {"thread_id": thread_id}},
    )
    ```

    LangGraph uses this thread ID to associate the execution with the conversation's existing checkpoint history.

3. **Determine the response**

    The graph returns its execution result, including the selected intent.

    - If the intent is `report`, the endpoint retrieves `final_report` and converts it into a JSON-compatible structure using `jsonable_encoder`.
        - A report response contains the generated report:
        ```python
        {
            "intent": "report",
            "final_report": {
                "coin_name": "Bitcoin",
                "findings": [...],
                "risks": [...],
                # Other report fields
            }
        }
        ```
    - Otherwise, it retrieves `discussion_response`.
        - A discussion response looks conceptually like this:
        ```python
        {
            "intent": "discussion",
            "discussion_response": "Bitcoin is currently..."
        }
        ```

4. **Persist the result**

    The endpoint calls `persist_agent_result()` to save the conversation metadata and, when applicable, the generated report.

    It receives the user ID, thread ID, original prompt, intent, response, and `is_new` flag, information needed to create or update these database records:
    - **New conversation:** Creates a Conversation record containing the thread ID, user ID, and a title generated from the response
    - **Existing conversation:** Updates its updated_at timestamp.
    - **Report response:** Creates a Report record containing the user ID, thread ID, original prompt, generated report data, and report title.

    The function commits the database transaction and returns the generated report ID.

    If the response is a discussion, no report record is created, so the returned report_id is None.

    The endpoint includes this ID in its response so the frontend can associate the generated report with its saved database record.

5. **Return the response**

    The endpoint returns the following JSON structure:

    ```json
    {
        "thread_id": "conversation-thread-id",
        "intent": "discussion",
        "response": "The agent response",
        "report_id": null
    }
    ```

    For a report response, `response` contains the generated report data and `report_id` contains its database ID. For a discussion response, `report_id` is `null`.

### Database Operations

The endpoint uses two functions from `database/operations.py`:

- `resolve_thread_id()`: Validates an existing conversation's ownership or generates a new thread ID.
- `persist_agent_result()`: Creates or updates conversation metadata and saves generated reports.

The actual conversation messages are not inserted into a separate messages table. LangGraph's checkpointer manages the message history and conversation state.

---

## Market Data Endpoints

These endpoints retrieve market information directly from CoinGecko. They do not invoke LangGraph or perform database operations.

Instead, they use in-memory caches to avoid repeatedly requesting the same data.

### `GET /market/ticker`

Returns the top 10 cryptocurrencies by market capitalization for the market ticker.

**Data source:** CoinGecko `/coins/markets`

**Request parameters sent to CoinGecko:**

| Parameter | Value | Purpose |
|---|---|---|
| `vs_currency` | `usd` | Return prices in USD |
| `order` | `market_cap_desc` | Sort by market capitalization, highest first |
| `per_page` | `10` | Return 10 cryptocurrencies |
| `page` | `1` | Retrieve the first page |
| `sparkline` | `false` | Exclude sparkline data |

**Response structure**

The endpoint formats the CoinGecko response into an `assets` array containing:

| Field | Description |
|---|---|
| `id` | CoinGecko cryptocurrency ID |
| `image` | Cryptocurrency image URL |
| `name` | Cryptocurrency name |
| `symbol` | Uppercase ticker symbol |
| `price_usd` | Current price in USD |
| `change_24h` | Percentage price change over 24 hours |

The response also includes `updated_at`, indicating when the data was fetched.

**Caching**

The endpoint uses an in-memory cache with a 60-second TTL. If a cached response is still valid, it is returned without making another CoinGecko request.

If the external request fails, the endpoint returns a `502` error.

### `GET /market/history`

Returns seven days of historical price data for four selected cryptocurrencies:

- Bitcoin
- Ethereum
- Solana
- XRP

**Data source:** CoinGecko `/coins/{coin_id}/market_chart`

The endpoint fetches each cryptocurrency's historical data using the `market_chart` endpoint with:

- `vs_currency`: `usd`
- `days`: `7`

The requests are executed concurrently using `asyncio.gather()`.

**Response structure**

The endpoint returns a JSON object containing the seven-day historical data for all four cryptocurrencies:

- `period`: Data range (`7d`)
- `assets`: Array of cryptocurrencies, each containing its CoinGecko ID and an array of historical price records (`timestamp`, `price_usd`, and `change_pct`)
- `updated_at`: Time the data was fetched

```json
{
  "period": "7d",
  "assets": [
    {
      "id": "bitcoin",
      "prices": [
        {
          "timestamp": 1796500800000,
          "price_usd": 92000.50,
          "change_pct": 0.0
        },
        {
          "timestamp": 1796504400000,
          "price_usd": 92500.00,
          "change_pct": 0.5435
        }
      ]
    },
    {
      "id": "ethereum",
      "prices": [
        {
          "timestamp": 1796500800000,
          "price_usd": 3100.00,
          "change_pct": 0.0
        }
      ]
    }
  ],
  "updated_at": "2026-12-06T20:00:00Z"
}
```

**Percentage change calculation**

The percentage change for each observation is calculated relative to the first available price:

$\text{change\_pct} = \left(\frac{\text{current price}}{\text{starting price}} - 1\right) \times 100$

The result is rounded to four decimal places.

**Caching**

The endpoint uses an in-memory cache with a 300-second TTL (5 minutes). All four assets share the same cached response.

If the request fails, the historical data is empty, or the expected response fields are missing, the endpoint returns a `502` error.

### `GET /market/global`

Returns global cryptocurrency market indicators.

**Data source:** CoinGecko `/global`

The endpoint extracts the following fields:

| Field | Description |
|---|---|
| `total_market_cap_usd` | Total cryptocurrency market capitalization in USD |
| `total_volume_24h_usd` | Total trading volume over 24 hours in USD |
| `btc_dominance_pct` | Bitcoin's percentage of total cryptocurrency market capitalization |
| `updated_at` | Update timestamp returned by CoinGecko |

**Caching**

The endpoint uses an in-memory cache with a 300-second TTL (5 minutes).

If the CoinGecko request fails or the expected response fields are missing, the endpoint returns a `502` error.

---

## Conversation Endpoints

These endpoints are defined in `routers/conversations.py`.

### `GET /conversations`

Returns all conversations belonging to a user.

**Query parameter**

| Parameter | Description |
|---|---|
| `user_id` | Identifies the user whose conversations should be retrieved |

The endpoint queries the `conversations` table, filters by `user_id`, and orders the results by `updated_at` in descending order.

It returns the conversation records, including their metadata.

No LangGraph checkpoint data is retrieved by this endpoint.

### `GET /conversations/{thread_id}`

Retrieves a conversation's messages and metadata.

**Query parameter**

| Parameter | Description |
|---|---|
| `user_id` | Identifies the user requesting the conversation |

**Request processing**

1. The endpoint queries the `conversations` table to verify that the conversation exists and belongs to the requesting user.
2. If it does not exist or does not belong to the user, a `404` response is returned.
3. It retrieves the latest LangGraph state using `app.state.agent.get_state()` and the conversation's thread ID.
4. It iterates through the stored messages and converts them into the format expected by the frontend.

**Message processing**

- `HumanMessage` instances are converted into messages with the `user` role.
- `AIMessage` instances are converted into messages with the `assistant` role.
- Assistant messages containing tool calls or empty content are skipped because they are internal workflow messages.
- The `intent` stored in each assistant message's `additional_kwargs` is included in the response.
- Report messages are decoded from JSON back into Python objects before being returned.

**Response structure**

```json
{
  "thread_id": "conversation-thread-id",
  "messages": [
    {
      "role": "user",
      "content": "Generate a Bitcoin report"
    },
    {
      "role": "assistant",
      "content": {},
      "intent": "report"
    }
  ]
}
```

The report content above is represented as an object; its actual fields are what's contained in the generated report.

The endpoint retrieves messages from LangGraph checkpoints rather than a separate messages table.

### `DELETE /conversations/{thread_id}`

Deletes a conversation, its associated reports, and its LangGraph checkpoints.

**Query parameter**

| Parameter | Description |
|---|---|
| `user_id` | Identifies the user requesting the deletion |

**Request processing**

1. Verifies that the conversation exists and belongs to the requesting user.
2. Deletes the conversation's LangGraph checkpoint data using:

   ```python
   request.app.state.checkpointer.delete_thread(thread_id)
   ```

3. Deletes all reports associated with the thread from the `reports` table.
4. Deletes the conversation record from the `conversations` table.
5. Commits the database transaction.

**Response**

```json
{
  "message": "Conversation deleted."
}
```

---

## Report Endpoints

These endpoints are defined in `routers/reports.py`.

### `GET /reports`

Returns a user's previously generated reports.

**Query parameter**

| Parameter | Description |
|---|---|
| `user_id` | Identifies the user whose reports should be retrieved |

The endpoint queries the `reports` table, filters by `user_id`, and orders the results by `created_at` in descending order.

Each report in the response contains:

| Field | Description |
|---|---|
| `id` | Report UUID |
| `title` | Report title |
| `thread_id` | Conversation in which the report was generated |
| `prompt` | Original user request |
| `created_at` | Report creation timestamp |

The full report data is not returned by this endpoint. It is retrieved separately when a specific report is opened.

### `GET /reports/{report_id}`

Retrieves a specific saved report.

**Query parameter**

| Parameter | Description |
|---|---|
| `user_id` | Identifies the user requesting the report |

The endpoint:

1. Validates the report UUID.
2. Queries the `reports` table using both the report ID and user ID.
3. Returns `404` if the report does not exist or does not belong to the user.
4. Returns the report's complete stored data.

**Response structure**

```json
{
  "id": "report-uuid",
  "title": "Bitcoin Market Report",
  "prompt": "Generate a 7 day report for Bitcoin",
  "report_data": {},
  "created_at": "timestamp"
}
```

The `report_data` field contains the complete generated report stored as JSONB in PostgreSQL.

---

## Database Operations

Database operations are handled through SQLAlchemy and the modules inside `database/`.

### Database Connection and Sessions

- `connection.py` builds the PostgreSQL connection URLs using environment variables.
- `session.py` creates the SQLAlchemy engine and `SessionLocal`, which provides database sessions for queries and transactions.
- `models.py` defines the database tables and their relationships.
- `operations.py` contains database functions used by the agent endpoint.

### Conversation Persistence

The `conversations` table stores conversation metadata:

| Field | Description |
|---|---|
| `thread_id` | Primary key and LangGraph thread identifier |
| `user_id` | Owner of the conversation |
| `title` | Conversation title |
| `created_at` | Creation timestamp |
| `updated_at` | Last update timestamp |

The `resolve_thread_id()` function checks conversation ownership before an existing thread is reused. Otherwise, it generates a new UUID when no matching conversation exists.

The `persist_agent_result()` function handles the metadata persistence:

- For a new conversation, it creates a `Conversation` record.
- For an existing conversation, it updates `updated_at`.
- It commits these changes after processing the interaction.

Conversation titles are generated by `get_conversation_title()`:

- For reports, the title is based on the cryptocurrency name in the report.
- For discussions, it uses the first line of the generated response after removing common Markdown heading and bold formatting.
- If no suitable title is found, it uses `New Conversation`.

### Report Persistence

The `reports` table stores generated report data:

| Field | Description |
|---|---|
| `id` | UUID primary key |
| `title` | Report title |
| `user_id` | Owner of the report |
| `thread_id` | Associated conversation |
| `prompt` | Original user request |
| `report_data` | Complete report stored as JSONB |
| `created_at` | Report creation timestamp |

When `persist_agent_result()` receives a report response, it creates a `Report` record containing the original prompt and complete report data.

It calls `db.flush()` to make the generated report ID available before committing the transaction. This ID is then returned by the `/agent` endpoint as `report_id`.

Discussion responses do not create report records.

### Conversation Messages and Checkpoints

Conversation messages are managed by LangGraph's PostgreSQL checkpointer, not by SQLAlchemy or a dedicated messages table.

The `thread_id` connects the conversation metadata in the `conversations` table to the corresponding LangGraph checkpoint history.

This separation allows the application to:

- Store and retrieve conversation metadata through SQLAlchemy.
- Maintain message history and graph state through LangGraph.
- Store generated reports independently in the `reports` table while linking them to their originating conversations.