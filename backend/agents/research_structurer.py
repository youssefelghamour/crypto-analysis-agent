"""LLM node responsible for structuring collected research result from the research agent"""
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
    ToolMessage,
)
from config import llm
from schemas.research import ResearchData


STRUCTURING_PROMPT = """
You convert the Research Agent's messages and tool results into a ResearchData object.

Rules:
- Extract the cryptocurrency identity and requested analysis period.
- Preserve the market, historical, and news data returned by the tools.
- Never invent or estimate missing values.
- Record coin identification failures in validation_error.
- Record market data failures in market_error.
- Record historical data failures in historical_error.
- Record news failures in news_error.
- Leave unavailable data fields empty or None as appropriate.
- Extract the news provider from the news tool response into news_provider.
- Preserve only the articles in news_data.
"""


structured_llm = llm.with_structured_output(ResearchData)


def research_structurer_node(state: dict) -> dict:
    """Converts collected tool results into validated structured research data
        It receives only the tool interactions for the current request and the Research Agent's final answer
    """

    messages = state["messages"]

    # Find the latest user request; messages after it belong to this request
    last_human_index = next(
        (
            i for i in range(len(messages) - 1, -1, -1)
            if isinstance(messages[i], HumanMessage)
        ),
        -1,
    )

    # Includes tool messages and results + the final research agent response
    current_cycle_messages = messages[last_human_index + 1:]

    # Make sure to keep tool requests and tool results, excluding unrelated conversation messages
    tool_messages = [
        message for message in current_cycle_messages
        if isinstance(message, ToolMessage)
        or (
            isinstance(message, AIMessage)
            and bool(message.tool_calls)
        )
    ]

    research_data = structured_llm.invoke(
        [
            SystemMessage(content=STRUCTURING_PROMPT),
            *tool_messages,
            AIMessage(content=state["research_agent_response"]),
        ]
    )

    return {"research_data": research_data}
