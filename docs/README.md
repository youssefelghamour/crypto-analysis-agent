# Crypto Analysis Agent

## Project Overview

Crypto Analysis Agent is a cryptocurrency market analysis application powered by an AI agent system. It combines AI-driven research and analysis with live cryptocurrency market data, historical price data, news retrieval and deterministic calculations performed in Python.

The goal is to help users understand market conditions through interactive discussions and structured analysis reports.

## Main Features

Within the same conversation, the AI system determines from the user's prompt whether the request requires a simple market discussion or a structured analysis report. This means a conversation can switch between the two types of responses depending on the user's prompts.

### Market Discussion

Users can ask questions about the cryptocurrency market and interact with the AI agent system. The system can retrieve relevant live market data and current news through its available tools and use that information to answer questions. Conversations are saved so users can return to previous discussions.

### Market Analysis Reports

Users can request structured market analysis reports for a specific cryptocurrency and time period. And unlike a regular discussion response, a report provides a structured analysis containing market data, relevant news articles, calculated metrics and visual charts.

The report workflow collects market data, historical prices and relevant news, then processes and analyzes the collected information.

Reports contain market insights, findings, risks, confidence levels, calculated metrics and visual charts. Generated reports are saved in the database and can be accessed later, either separately through the Reports page or within the conversation where they were generated.

### Market Overview

The application also provides an overview of market conditions, including cryptocurrency prices, market performance and tracked assets.

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, FastAPI |
| AI Orchestration | LangGraph, LangChain |
| Language model | Groq API — `openai/gpt-oss-120b` |
| Database | PostgreSQL |
| Frontend | React, Vite |
| Charts | Recharts |
| Data sources | CoinGecko, Google News, GDELT |

## Project Structure

The project is divided into two main parts:

- **Backend (`backend/`)** - Handles API requests, AI agents, LangGraph workflows, external data retrieval, calculations and database operations.
- **Frontend (`frontend/`)** - Provides the user interface for market information, discussions and generated reports.

The backend is organized into the following modules:

| Module | Responsibility |
|---|---|
| `agents/` | AI agents and processing nodes |
| `graphs/` | LangGraph workflows and shared state |
| `tools/` | Market data and news retrieval |
| `analytics/` | Deterministic financial calculations |
| `database/` | Database connection, models and operations |
| `routers/` | API routes for conversations and reports |
| `schemas/` | Data schemas used by the application |
| `tests/` | Automated tests |

The frontend contains the main application, market components and report views.

## Architecture at a Glance

The application follows a backend/frontend architecture.

The frontend communicates with the FastAPI backend, which handles requests and invokes the main LangGraph graph.

The main graph routes requests to either the discussion workflow or the report workflow. These workflows use specialized agents and tools to retrieve and process information.

For report generation, the collected data passes through research, metrics calculation, analysis and report building before the final report is returned and saved.

## Documentation

The following documents explain the implementation in more detail.

```text
docs/
│
├── README.md                                     # Project overview and documentation index
│
├── backend/
│   ├── backend-architecture.md                   # Backend components and how they fit together
│   └── api-and-request-flow.md                   # Endpoints, request handling and response flow
│
├── langgraph/
│   ├── graph-architecture.md                     # Main graph, subgraphs and execution flow
│   ├── state.md                                  # State fields, reducers and data lifecycle
│   ├── nodes-and-agents.md                       # Node responsibilities, logic, inputs, outputs and schemas
│   ├── tools-and-data-retrieval.md               # Tools, tool calling and retrieved data
│   ├── discussion-workflow.md                    # Discussion workflow and data flow
│   ├── report-workflow.md                        # Report workflow and data flow
│   └── checkpointing-and-conversations.md        # Threads, checkpoints and conversation continuity
│
├── database/
│   └── database-architecture.md                  # Tables, relationships, persistence and retrieval
│
└── frontend/
    └── frontend-architecture.md                  # React structure, pages, components and API communication
```

### Backend

- [Backend Architecture](backend/backend-architecture.md)
- [API and Request Flow](backend/api-and-request-flow.md)

### LangGraph

- [Graph Architecture](langgraph/graph-architecture.md)
- [State](langgraph/state.md)
- [Nodes and Agents](langgraph/nodes-and-agents.md)
- [Tools and Data Retrieval](langgraph/tools-and-data-retrieval.md)
- [Discussion Workflow](langgraph/discussion-workflow.md)
- [Report Workflow](langgraph/report-workflow.md)
- [Checkpointing and Conversations](langgraph/checkpointing-and-conversations.md)

### Database

- [Database Architecture](database/database-architecture.md)

### Frontend

- [Frontend Architecture](frontend/frontend-architecture.md)


## Data Sources

The application uses external data providers to retrieve cryptocurrency market information and global news and events:

- **Global Events & News Data:** Data provided by the [The GDELT Project](https://gdeltproject.org).
- **Cryptocurrency Market Data:** Data provided by [CoinGecko](https://www.coingecko.com).
- **News articles** retrieved through [Google News](https://news.google.com).

