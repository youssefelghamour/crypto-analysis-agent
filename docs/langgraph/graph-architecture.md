# Graph Architecture

## Overview

The application uses a main LangGraph workflow to route user requests to one of two workflows:

- **Discussion:** Handles conversational questions using an LLM with access to cryptocurrency tools
- **Report:** Collects cryptocurrency research, calculates market metrics, generates an analysis, and builds a structured report

The report workflow contains a research subgraph responsible for collecting and structuring the required data.

## Graph Structure

The main graph is built using `AnalysisState` and consists of four nodes:

- `planner`: Determines whether the request should be handled as a discussion or report
- `discussion`: Runs the discussion subgraph and returns its response
- `report`: Runs the report subgraph
- `append_report_message`: Adds the completed report to the conversation history as an AI message

The planner routes execution based on its selected intent.

## Execution Flow

```mermaid
flowchart TD
    START([START]) --> planner

    planner -->|discussion| discussion_start
    planner -->|report| report_start

    subgraph DISCUSSION["Discussion Subgraph"]
        direction TD
        discussion_start([Discussion Start]) --> discussion_agent
        discussion_agent -->|Tool calls| discussion_tools
        discussion_tools --> discussion_agent
        discussion_agent -->|No tool calls| discussion_end([Discussion End])
    end

    discussion_end --> END([END])

    subgraph REPORT["Report Subgraph"]
        direction TD
        report_start([Report Start]) --> research_start

        subgraph RESEARCH["Research Subgraph"]
            direction TD
            research_start([Research Start]) --> research_agent
            research_agent -->|Tool calls| research_tools
            research_tools --> research_agent
            research_agent -->|Research complete| structurer
            structurer --> map_research_data
            map_research_data --> research_end([Research End])
        end

        research_end --> metrics
        metrics --> analyst
        analyst --> report_builder
        report_builder --> report_end([Report End])
    end

    report_end --> append_report_message
    append_report_message --> END
```

## Workflow Connections

### Discussion workflow

The main graph registers discussion as a wrapper node around the discussion subgraph.

Before invoking the subgraph, the wrapper prepares the conversation history by:

- Removing tool messages and AI messages containing tool calls
- Removing bulky `price_history` and `volume_history` fields from previous report messages

The discussion subgraph uses `MessagesState` and contains two nodes:

- `discussion_agent`: Generates a response or requests tool execution
- `tools`: Executes the requested tools

After tool execution, the graph returns to the discussion agent. This loop continues until the agent produces a response without tool calls.

The wrapper then returns the updated message history, the final discussion response, and the completed status to the main graph.

### Report workflow

The report graph is registered directly as a node in the main graph and uses the shared `AnalysisState`.

It executes four nodes sequentially:

1. `research`: Collects and structures the cryptocurrency research data
2. `metrics`: Extracts current market indicators and calculates additional metrics using Python
3. `analyst`: Interprets the research evidence and calculated metrics
4. `report_builder`: Assembles the final validated `MarketReport`

After the report graph finishes, `append_report_message` adds the final report to the conversation history as a JSON AI message, tagged with the report intent.

### Research subgraph

The research subgraph is part of the report workflow. It contains four nodes:

- `research_agent`: Identifies the cryptocurrency and requests the required data using tools
- `tools`: Executes requested tools and stores full historical data directly in the state, replacing its tool message with a short confirmation
- `structurer`: Converts the research agent's tool interactions and final response into a validated `ResearchData` object
- `map_research_data`: Maps the structured research fields into the corresponding `AnalysisState` fields

The research agent loops between itself and the tools node until it has finished collecting the research. It then proceeds to the structurer and data-mapping nodes.

## State and Checkpointing

- The main graph uses `AnalysisState` to manage the request, routing decision, conversation messages, research data, calculated metrics, analysis, final report, and workflow status.
- The report and research subgraphs also use `AnalysisState`, allowing their nodes to update the shared workflow state.
- The discussion subgraph uses LangGraph's `MessagesState` because it only needs to manage conversation messages.
- The main graph is compiled with a PostgreSQL checkpointer. This allows conversation state to persist between requests using the configured thread ID.