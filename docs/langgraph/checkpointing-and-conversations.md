# Checkpointing and Conversations

The application uses LangGraph checkpointing to preserve conversation state between requests. This allows a user to continue an existing conversation without manually sending the entire conversation history with every request.

## 1. PostgreSQL checkpointer

The main graph is compiled with a PostgreSQL checkpointer (`PostgresSaver`).

The checkpointer saves graph state as checkpoints in PostgreSQL. Since `AnalysisState` contains the `messages` field, this also preserves the conversation messages and other relevant graph state.

When the graph is invoked again with the same thread identifier, LangGraph can retrieve the previous checkpoint and continue from the saved state.

## 2. Thread ID

Each conversation is associated with a unique `thread_id`.

The frontend sends this identifier with subsequent requests to the `/agent` endpoint.

The backend passes it to LangGraph as part of the configurable execution context. The checkpointer uses it to identify which conversation's state should be loaded and updated.

- New conversation: a new `thread_id` is created.
- Existing conversation: its `thread_id` is reused to continue from the saved state.

Different thread IDs keep their conversation states separate.

## 3. Conversation persistence

The application uses two complementary persistence mechanisms:

**LangGraph checkpoints**

Store the graph state, including conversation messages, so the agent can continue previous conversations.

**Conversations table**

Stores application-level conversation metadata, such as:

- `thread_id`
- `user_id`
- `title`
- `created_at`
- `updated_at`

The conversations table supports listing and managing conversations in the application. It is not used as a separate source of message history.

## 4. Request lifecycle

```mermaid
flowchart TD
    A[Frontend sends request with thread_id] --> B[Backend invokes main graph]
    B --> C[Checkpointer loads conversation state]
    C --> D[Graph processes the request]
    D --> E[Graph returns updated state]
    E --> F[Checkpointer saves checkpoint]
    F --> G[Backend returns response]
    G --> H[Frontend sends next request with same thread_id]
    H --> B
```

This allows the conversation to continue across multiple requests while keeping the graph state in PostgreSQL.