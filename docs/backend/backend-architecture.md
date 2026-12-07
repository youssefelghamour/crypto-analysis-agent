# Backend Architecture

## Overview

The backend is responsible for handling frontend requests, executing AI workflows, retrieving external data, performing financial calculations, and managing database operations.

It is built with **FastAPI** and uses **LangGraph** to coordinate the AI workflows.

## Backend Structure

```text
backend/
│
├── agents/           # AI agents and processing nodes
├── analytics/        # Deterministic financial calculations
├── database/         # Database connection, models and operations
├── graphs/           # LangGraph workflows and shared state
├── routers/          # API endpoints for conversations and reports
├── schemas/          # Data structures and validation schemas
├── tests/            # Automated tests
├── tools/            # External market data and news retrieval
│
├── api.py            # FastAPI application and endpoint registration
├── config.py         # Application configuration
└── requirements.txt
```

## Main Components

### API Layer

The API layer receives requests from the frontend and returns responses.

- `api.py` initializes the FastAPI application and registers the routers.
- `routers/` contains the endpoints responsible for handling conversation and report requests.

### AI Workflow Layer

The AI workflow layer handles the application's reasoning and processing logic through LangGraph.

- `graphs/` defines the main graph, specialized workflows, and shared state.
- `agents/` contains the agents and processing nodes executed within those workflows.
- `tools/` provides functions that agents can call to retrieve market data and news.

The main graph determines whether a user request should follow the discussion workflow or the report workflow.

### Analytics Layer

The `analytics/` directory contains deterministic Python calculations used to process market data and calculate financial indicators.

These calculations do not rely on the LLM.

### Database Layer

The `database/` directory handles PostgreSQL interactions, including database connections, table models, and operations for storing and retrieving conversations and reports.

### Schemas

The `schemas/` directory defines the data structures used to organize and validate information exchanged between agents and processing nodes.

### Tests

The `tests/` directory contains automated tests for individual components and complete workflows.

## Request Flow

When the frontend sends a request, the backend processes it through the following flow:

1. The API receives the request through the appropriate router.
2. The request is passed to the main LangGraph workflow.
3. The main graph has a planner LLM node that determines the appropriate workflow based on the user's prompt.
4. The selected workflow executes its agents and tools, retrieving and processing the required information.
5. For report requests, the workflow also performs financial calculations, generates the analysis, and builds the final report.
6. The result is returned to the API, which sends the response back to the frontend.

Conversation checkpoints and generated reports are persisted in PostgreSQL through their respective database mechanisms.

For the detailed execution flow of each workflow, see the [LangGraph documentation](../langgraph/graph-architecture.md).