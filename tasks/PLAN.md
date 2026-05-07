---
name: Weather News Agent
overview: Build a terminal-based LangGraph agent that answers weather and news questions using MCP servers (Open-Meteo + news-aggregator), with session memory, output validation, and an evaluation module.
todos:
  - id: task-01-project-setup
    content: "Create tasks/01_project_setup.md - Initialize project: pyproject.toml, requirements.txt, .env.example, directory structure, basic config.py with Pydantic Settings"
    status: in_progress
  - id: task-02-llm-config
    content: Create tasks/02_llm_config.md - Implement src/llm.py with AzureChatOpenAI singleton using EPAM DIAL credentials
    status: pending
  - id: task-03-mcp-integration
    content: "Create tasks/03_mcp_integration.md - Implement src/mcp/ module: MCP client lifecycle, weather tools loader, news tools loader using langchain-mcp-adapters"
    status: pending
  - id: task-04-agents
    content: "Create tasks/04_agents.md - Implement 4 agents: weather, news, aggregator, validator with system prompts and tool bindings"
    status: pending
  - id: task-05-orchestrator
    content: Create tasks/05_orchestrator.md - Build LangGraph StateGraph supervisor that routes queries, manages agent flow, and integrates MemorySaver
    status: pending
  - id: task-06-cli-interface
    content: "Create tasks/06_cli_interface.md - Implement src/main.py terminal UI: input loop, session management, graceful shutdown"
    status: pending
  - id: task-07-evaluation
    content: "Create tasks/07_evaluation.md - Build evaluation module: dataset, LLM-as-judge metrics, runner, and markdown report generation"
    status: pending
  - id: task-08-documentation
    content: Create tasks/08_documentation.md - Write README.md covering architecture, capabilities, tech stack, execution guide, and evaluation results
    status: pending
isProject: false
---

# Weather & News Agent Implementation Plan

## Architecture

```mermaid
graph TD
    User[User CLI Input] --> Router[Supervisor/Router Agent]
    Router -->|off-topic query| Decline[Polite Decline]
    Router -->|weather query| WeatherAgent[Weather Agent]
    Router -->|news query| NewsAgent[News Agent]
    Router -->|mixed query| WeatherAgent
    Router -->|mixed query| NewsAgent
    WeatherAgent --> MCP_Weather["Open-Meteo MCP (npx, stdio)"]
    NewsAgent --> MCP_News["News Aggregator MCP (uvx, stdio)"]
    WeatherAgent --> Aggregator[Aggregator Agent]
    NewsAgent --> Aggregator
    Aggregator --> Validator[Validator Agent]
    Validator --> User
    Decline --> User
    Memory[MemorySaver] -.-> Router
```

## Technology Stack

- **Python 3.11+**, LangGraph, LangChain
- **LLM**: Azure OpenAI via EPAM DIAL (`langchain_openai.AzureChatOpenAI`)
- **MCP Integration**: `langchain-mcp-adapters` (converts MCP tools to LangChain BaseTool)
- **Weather MCP**: `open-meteo-mcp-server` (Node.js, runs via `npx`)
- **News MCP**: `news-aggregator-mcp-server` (Python, runs via `uvx`)
- **Memory**: LangGraph `MemorySaver` (in-process, session-scoped)
- **UI**: Terminal input loop (no rich/curses, plain text like claude code)

## Project Structure

```
task_3_weather_agent/
├── spec/spec.md
├── tasks/                        # Sequential implementation tasks
├── src/
│   ├── __init__.py
│   ├── main.py                   # CLI entry point + input loop
│   ├── config.py                 # Pydantic Settings (env vars)
│   ├── llm.py                    # AzureChatOpenAI singleton
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── weather.py            # Weather ReAct agent
│   │   ├── news.py               # News ReAct agent
│   │   ├── aggregator.py         # Combines multi-source outputs
│   │   └── validator.py          # Validates output quality/safety
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── client.py             # MCP client lifecycle manager
│   │   ├── weather_tools.py      # Open-Meteo MCP tool loader
│   │   └── news_tools.py         # News MCP tool loader
│   ├── memory/
│   │   ├── __init__.py
│   │   └── session.py            # MemorySaver + thread_id management
│   └── graph/
│       ├── __init__.py
│       └── orchestrator.py       # LangGraph StateGraph (supervisor)
├── evaluation/
│   ├── __init__.py
│   ├── dataset.json              # 10-15 test cases
│   ├── metrics.py                # LLM-as-judge relevance scorer
│   ├── runner.py                 # Runs eval, produces report
│   └── run_eval.py               # CLI entry point for eval
├── results/
│   └── evaluation_report.md
├── .env.example
├── requirements.txt
├── README.md
└── pyproject.toml
```

## Key Design Decisions

### MCP Integration via langchain-mcp-adapters

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

async with MultiServerMCPClient({
    "open-meteo": {
        "command": "npx",
        "args": ["-y", "-p", "open-meteo-mcp-server", "open-meteo-mcp-server"],
        "transport": "stdio",
    },
    "news-aggregator": {
        "command": "uvx",
        "args": ["news-aggregator-mcp-server"],
        "transport": "stdio",
    }
}) as client:
    tools = client.get_tools()
```

### Agent Construction Pattern

Each specialized agent uses `create_react_agent` with its subset of MCP tools:

```python
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

weather_agent = create_react_agent(
    model=llm,
    tools=weather_tools,
    prompt=weather_system_prompt,
    checkpointer=MemorySaver()
)
```

### LLM Initialization ([src/llm.py](src/llm.py))

Following the pattern from the referenced hfi_rag project:

```python
from langchain_openai import AzureChatOpenAI
from src.config import settings

llm = AzureChatOpenAI(
    azure_endpoint=settings.azure_endpoint,
    api_key=settings.azure_api_key,
    azure_deployment=settings.azure_deployment,
    api_version=settings.api_version,
    temperature=0.3,
)
```

### Supervisor/Orchestrator Graph

The orchestrator is a LangGraph `StateGraph` that:
1. Receives user input
2. **Classifies intent**: weather, news, mixed, or **off-topic**
3. If off-topic — returns a polite decline ("I can only help with weather and news questions")
4. Routes to Weather Agent, News Agent, or both
5. Passes tool results to Aggregator Agent (formats a coherent answer)
6. Passes aggregated answer to Validator Agent (checks for hallucinations, safety)
7. Returns validated response to user

### Scope Guardrail (Off-Topic Rejection)

The Router's system prompt explicitly limits the agent's domain to weather and news. When a query is classified as off-topic (math, coding, general knowledge, etc.), the graph short-circuits to a polite decline without invoking any tools. This is enforced at the routing level, not just in individual agent prompts.

### Evaluation Strategy

**Primary Metric**: Answer Relevance (scored 1-5 by LLM-as-judge)
- Does the response correctly address the user's question?
- Did the agent use the appropriate tool (weather vs news)?
- Is the information presented coherently?

**Dataset**: 10-15 test cases covering:
- Pure weather queries ("What's the weather in Berlin?")
- Pure news queries ("Latest tech news today")
- Mixed queries ("Any weather warnings and related news for Tokyo?")
- Off-topic queries that must be declined ("Solve 2+2", "Write me a poem")
- Follow-up questions (testing memory)
- Edge cases (unknown cities, ambiguous queries)

**Runner**: Executes each test case, collects responses, scores with LLM-as-judge, outputs markdown report.

## Dependencies (requirements.txt)

- `langgraph>=0.3`
- `langchain-openai`
- `langchain-mcp-adapters>=0.1`
- `mcp>=1.6`
- `pydantic-settings`
- `python-dotenv`

## Prerequisites

- Node.js >= 22 (for open-meteo MCP via npx)
- Python >= 3.11
- `uv` / `uvx` installed (for news MCP)
- Azure OpenAI API credentials (EPAM DIAL)
