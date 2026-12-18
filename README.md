
<div align="center">
  <img
    src="frontend/src/assets/logo.jpeg"
    alt="RECON drongo logo"
    width="140"
    style="border-radius: 16px;"
  />
  
  <h1>Recon</h1>
  <p><strong>AI-powered, multi-agent cryptocurrency research and market analysis</strong></p>

  <p>
    <a href="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white"><img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python"></a>
    <a href="https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB"><img src="https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB" alt="React"></a>
    <a href="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white"><img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI"></a>
    <a href="https://img.shields.io/badge/LangGraph-1C3C3C"><img src="https://img.shields.io/badge/LangGraph-1C3C3C" alt="LangGraph"></a>
    <a href="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white"><img src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL"></a>
    <a href="https://img.shields.io/badge/Groq-F55036"><img src="https://img.shields.io/badge/Groq-F55036" alt="Groq"></a>
  </p>

  https://github.com/user-attachments/assets/caf24414-870b-44f4-a667-39fa4ed09e3a

</div>

## Overview

A multi-agent platform combining market data, news research, financial metrics, and AI-driven analysis to generate structured cryptocurrency reports.

> Crypto Analysis Agent uses **LangGraph** to coordinate AI-driven cryptocurrency research, market data retrieval, and financial analysis.

It provides two main workflows:

- **Market Discussion** — Conversational cryptocurrency assistance with access to market data and news
- **Research Reports** — Multi-step research and analysis producing structured reports with metrics, historical trends, news, findings, risks, and outlook

## Features

| Capability | Description |
| :-- | :-- |
| Market Discussion | Persistent AI conversations and market information retrieval |
| Research Reports | Structured reports generated through coordinated research and analysis |
| Financial Metrics | Deterministic Python calculations and interactive charts |
| News Research | Cryptocurrency news retrieval and analysis |
| Conversation Persistence | Stateful conversations using LangGraph checkpointing |
| Report Management | Independent report storage and retrieval |

## Architecture

```mermaid
flowchart TB
    USER([User]) --> FRONTEND[React Frontend]
    FRONTEND --> API[FastAPI Backend]
    API <-->|Agent request / graph result| MAIN

    subgraph MAIN["Main Graph"]
        direction TB
        PLANNER[Planner]

        PLANNER -->|Discussion| DISCUSSION
        PLANNER -->|Report| REPORT

        subgraph DISCUSSION["Discussion Subgraph"]
            direction TB
            DISCUSSION_AGENT[Discussion Agent]
            DISCUSSION_TOOLS[ToolNode: Market and News Tools]

            DISCUSSION_AGENT -->|Tool calls| DISCUSSION_TOOLS
            DISCUSSION_TOOLS --> DISCUSSION_AGENT
        end

        subgraph REPORT["Report Subgraph"]
            direction TB

            subgraph RESEARCH["Research Subgraph"]
                direction TB
                RESEARCH_AGENT[Research Agent]
                RESEARCH_TOOLS[ToolNode: Market and News Tools]
                STRUCTURER[Research Structurer]
                MAP_DATA[Map Research Data]

                RESEARCH_AGENT -->|Tool calls| RESEARCH_TOOLS
                RESEARCH_TOOLS --> RESEARCH_AGENT
                RESEARCH_AGENT -->|Research complete| STRUCTURER
                STRUCTURER --> MAP_DATA
            end

            METRICS[Metrics Node]
            ANALYST[Analyst Node]
            BUILDER[Report Builder]

            RESEARCH --> METRICS
            METRICS --> ANALYST
            ANALYST --> BUILDER
        end

        REPORT --> APPEND[Append Report Message]

        DISCUSSION --> END_NODE([End])
        APPEND --> END_NODE
    end

    API <-->|Other endpoints: Market Data and Live Metrics| MARKET_ENDPOINTS[Market and Metrics Endpoints]

    MAIN <-->|Checkpointing| DB[(PostgreSQL)]
    API <-->|Conversations and Reports| DB

    style MAIN fill:#1E293B,stroke:#475569,color:#E2E8F0,stroke-width:2px
    style DISCUSSION fill:#172B3D,stroke:#3B6685,color:#CBD5E1
    style REPORT fill:#1C302B,stroke:#426B58,color:#CBD5E1
    style RESEARCH fill:#243B32,stroke:#527A64,color:#E2E8F0
```

The main graph routes requests to either the discussion or report workflow. The report workflow executes research, metrics calculation, analysis, and report construction sequentially. Its result returns to the main graph, where the generated report is appended to the conversation messages before the graph returns its result to the backend.

> The FastAPI backend also serves market data and market metrics directly through dedicated endpoints. Both LangGraph checkpointing and application data persistence use the same PostgreSQL database.

## Technology Stack

| Layer | Technologies |
| :-- | :-- |
| Frontend | React, Vite, Recharts |
| Backend | Python, FastAPI |
| AI orchestration | LangGraph |
| Language model | GPT-OSS 120B through Groq |
| Database | PostgreSQL |
| Market data | CoinGecko |
| News retrieval | Google News, GDELT |

## Documentation

Project documentation is organized by application layer and responsibility.

- [Backend](docs/backend/) — Architecture and API request flow
- [LangGraph](docs/langgraph/) — Graph architecture, state, nodes, agents, tools, and workflows
- [Database](docs/database/) — Data models and persistence
- [Frontend](docs/frontend/) — Application architecture and structure

## Getting Started

### Requirements

Python, Node.js, PostgreSQL, and a Groq API key.

### Clone the repository

```bash
git clone https://github.com/youssefelghamour/crypto-analysis-agent.git
cd crypto-analysis-agent
```

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure `backend/.env` with your Groq API key and PostgreSQL connection settings.

Create the database:

```sql
CREATE DATABASE crypto_agent_db;
```

Start the FastAPI application using the configured Uvicorn entry point.

```bash
python -m uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend uses `http://127.0.0.1:8000` as its default API URL. Configure `VITE_API_URL` to override it.


## Data Sources

The application uses external data providers to retrieve cryptocurrency market information and global news and events:

- **Global Events & News Data:** Data provided by the [The GDELT Project](https://gdeltproject.org).
- **Cryptocurrency Market Data:** Data provided by [CoinGecko](https://www.coingecko.com).
- **News articles** retrieved through [Google News](https://news.google.com).
