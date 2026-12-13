
"""Main LangGraph workflow orchestrating discussion and report requests."""

import json

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.graph import StateGraph, START, END

from agents.planner import planner_node
from graphs.state import AnalysisState
from graphs.discussion import build_discussion_graph
from graphs.report import build_report_graph


def build_main_graph(checkpointer):
    """Build the main workflow and configure persistent checkpointer"""

    discussion_graph = build_discussion_graph()
    report_graph = build_report_graph()

    def discussion_node(state: AnalysisState) -> dict:
        """Run the discussion subgraph using the stored conversation history

            This wrapper node controls what's passed down from the discussion subgraph's state
            to the global state of the main graph

            It explicitly returns the full message history, including the new response
            Since messages uses the add_messages reducer (see state.py) that matches messages by ID,
            it doesn't append a second copy of existing messages
            the history isn't duplicated, and only the response and tool call messages are included

            Unlike the discussion subgraph, the report subgraph is registered
            directly as a node in the main graph, without a wrapper
            LangGraph automatically propagates its state updates to the main graph
        """
        # History of the conversation passed down to the discussion agent for context,
        # inluding only Human and AI messages, we remove:
        #   all old AI messages containing the tool calls
        #   old ToolMessage containing the tool's results
        conversation_messages = []

        for message in state["messages"]:
            # Remove/don't include tool messages and assistant tool-call messages
            if message.type == "tool":
                continue

            if isinstance(message, AIMessage) and message.tool_calls:
                continue

            # Remove bulky price and volume history from report messages
            if isinstance(message.content, str):
                content = message.content
                try:
                    data = json.loads(content)

                    # Make sure it's a report message
                    if isinstance(data, dict):
                        data.pop("price_history", None)
                        data.pop("volume_history", None)

                        # Remove bulky time series of indicators from metrics in report messages
                        metrics = data.get("metrics", {})

                        if isinstance(metrics, dict):
                            for key in ("sma", "ema", "rsi", "macd", "volatility", "drawdown"):
                                metrics.pop(key, None)

                        content = json.dumps(data)
                        message = message.model_copy(update={"content": content})
                        
                except (json.JSONDecodeError, TypeError):
                    pass

            conversation_messages.append(message)

        result = discussion_graph.invoke({
            "messages": conversation_messages
        })

        messages = list(result["messages"])

        # Find its index of the final assistant response, bypassing tool-call messages
        response_index = next(
            (
                i for i in range(len(messages) - 1, -1, -1)
                if isinstance(messages[i], AIMessage) and not messages[i].tool_calls
            ),
            None,
        )

        response = None

        # Update the response by adding the intent (dicsussion) in additional_kwargs
        if response_index is not None:
            response = messages[response_index]
            response = response.model_copy(
                update={
                    "additional_kwargs": {
                        **response.additional_kwargs,
                        "intent": state["intent"],
                    }
                }
            )
            messages[response_index] = response

        return {
            "messages": messages,
            "discussion_response": str(response.content) if response else None,
            "status": "completed",
        }
    

    def append_report_message(state: AnalysisState) -> dict:
        """Append the final report to the conversation messages"""

        final_report = state["final_report"]

        if final_report is None:
            return {}

        return {
            "messages": [
                AIMessage(
                    content=final_report.model_dump_json(),
                    additional_kwargs={"intent": state["intent"]},
                )
            ]
        }
    

    def route_request(state: AnalysisState) -> str:
        """Select the workflow based on the planner's decision"""

        return state["intent"]


    # Build the main graph
    graph_builder = StateGraph(AnalysisState)

    graph_builder.add_node("planner", planner_node)
    graph_builder.add_node("discussion", discussion_node)
    graph_builder.add_node("report", report_graph)
    graph_builder.add_node("append_report_message", append_report_message)


    graph_builder.add_edge(START, "planner")

    graph_builder.add_conditional_edges(
        "planner",
        route_request,
        {
            "discussion": "discussion",
            "report": "report",
        },
    )

    graph_builder.add_edge("discussion", END)
    graph_builder.add_edge("report", "append_report_message")
    graph_builder.add_edge("append_report_message", END)

    graph = graph_builder.compile(checkpointer=checkpointer)

    return graph
