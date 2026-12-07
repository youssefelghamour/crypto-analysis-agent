# Discussion Workflow

The discussion workflow handles general cryptocurrency questions. It allows the LLM to answer directly or call tools when additional market data or news is needed.

```mermaid
flowchart TD
    START([START]) --> AGENT[Discussion Agent]
    AGENT --> CHECK{Tool calls?}
    CHECK -->|Yes| TOOLS[Execute Tools]
    TOOLS --> AGENT
    CHECK -->|No| END([END])
```

## 1. Main graph routing

When the planner selects the `discussion` intent, the main graph routes execution to `discussion_node`.

Before invoking the discussion subgraph, this node prepares the conversation history.

## 2. Prepare conversation history

The node filters the existing `messages` before passing them to the discussion subgraph:

- Removes `ToolMessage` entries because tool outputs are not part of the frontend conversation history, and wouldn't be necessary for the LLM since it will have all the strcutured data in responses, and the results in discussion messages.
- Removes `AIMessage` entries containing tool calls because they represent internal tool interactions.
- Removes `price_history` and `volume_history` from JSON report messages to reduce the amount of historical data sent to the LLM.

This keeps the conversation context focused on user messages and assistant responses without repeatedly including large or internal data.

## 3. Discussion subgraph execution

The subgraph receives the filtered conversation history through its `messages` state. Then the `discussion_agent` invokes the LLM with the conversation messages and its system instructions.

There are two possible outcomes:

- **No tool calls**: The assistant has enough information to answer. The subgraph reaches `END`.
- **Tool calls**: The graph routes execution to the `tools` node. The tools are executed, and their results are added as `ToolMessage` entries. Execution then returns to `discussion_agent`, which can use those results to formulate an answer or request additional tools.
    - This loop continues until the assistant produces a response without tool calls.

## 4. Return the discussion result

After the subgraph finishes, `discussion_node`:

1. Retrieves the returned messages.
2. Finds the latest assistant message that does not contain tool calls.
3. Copies that message and adds the selected intent to its `additional_kwargs`.
4. Extracts its content as `discussion_response`.

It returns the updated messages, the discussion response, and `status="completed"` to the main graph.

The intent metadata allows the conversation history to distinguish discussion responses from report messages.

## 5. Resulting state

The main graph receives the updated state and reaches `END` through the discussion branch.

The relevant fields contain:

- `messages`: conversation history, including the assistant's final response.
- `discussion_response`: the final response content as a string.
- `intent`: `discussion`.
- `status`: `completed`.

The conversation messages are persisted through the main graph's checkpointer, allowing subsequent requests on the same thread to continue the conversation.