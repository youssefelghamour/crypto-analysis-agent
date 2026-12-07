# Database Architecture

The application uses PostgreSQL to persist conversation metadata, generated reports, and LangGraph checkpoints.

## 1. Database

- **Database:** `crypto_agent_db`
- **Database system:** PostgreSQL
- **Port:** `5432`

The application uses two main tables. LangGraph also manages its own checkpoint tables.

## 2. Application tables

### `conversations`

Stores metadata for each conversation.

| Column | Purpose |
|---|---|
| `thread_id` | Identifies the LangGraph conversation thread |
| `user_id` | Identifies the associated user |
| `title` | Conversation title |
| `created_at` | Creation timestamp |
| `updated_at` | Last update timestamp |

The `thread_id` connects a conversation to its LangGraph checkpoint history.

### `reports`

Stores generated market reports independently of the conversation history.

| Column | Purpose |
|---|---|
| `id` | Unique report identifier (UUID) |
| `title` | Report title |
| `user_id` | Identifies the associated user |
| `thread_id` | Conversation that generated the report |
| `prompt` | Original report request |
| `report_data` | Complete report stored as JSONB |
| `created_at` | Report creation timestamp |

Storing the report as JSONB preserves its structured data, including metrics, price history, news, analysis, data sources, and limitations.

## 3. LangGraph checkpoint storage

LangGraph uses PostgreSQL through `PostgresSaver` to persist graph checkpoints.

A checkpoint stores the graph state at a particular point in execution. This includes the `messages` field, but also other `AnalysisState` fields such as research data, market data, metrics, analysis, and the final report when present.

Each conversation uses its `thread_id` to retrieve the corresponding checkpoint history and continue execution.

LangGraph manages its own checkpoint tables; these are separate from the application's `conversations` and `reports` tables.

## 4. How the data is used

### Conversation continuity

1. The frontend sends a `thread_id` with the user's request.
2. The backend passes it to LangGraph through the graph configuration.
3. LangGraph retrieves the corresponding checkpoint state.
4. The graph continues execution using that state.
5. New checkpoints are persisted during execution.

The `conversations` table stores the metadata used to display and retrieve conversations. The checkpoint storage maintains the actual graph state, including conversation messages.

### Report persistence

1. The report workflow produces a `final_report`.
2. The backend saves the report data in the `reports` table.
3. The frontend retrieves saved reports through the reports API.
4. Opening a saved report retrieves its stored JSONB data without running the report workflow again.

## 5. Relationships

- A conversation is identified by its `thread_id`, which is also used by LangGraph checkpointing.
- A conversation can have multiple reports, while each report belongs to one conversation through `thread_id` (one-to-many).
- Both tables include `user_id` to associate records with a user.

There is currently no separate `users` table or authentication system. The frontend uses `localStorage` to simulate user identification.

There is also no separate `messages` table. Message history is maintained as part of LangGraph's checkpointed state.