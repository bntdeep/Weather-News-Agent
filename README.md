# Weather & News Agent

A terminal-based multi-agent system that answers questions about current weather and latest news using LangGraph, MCP servers, and Azure OpenAI.

---

## Architecture

```
User Input (CLI)
      │
      ▼
┌─────────────────┐
│  classify_intent│  ← LLM classifies: weather / news / mixed / off_topic
└────────┬────────┘
         │
    ┌────┴──────────────────────────────────┐
    │          intent routing               │
    ▼                  ▼              ▼     ▼
weather_node      news_node      mixed:   decline_node
    │                  │          both        │
    │     (mixed)      │           │          │
    └──────────────────┘           │          │
             │ ◄─────────────────┘           │
             ▼                               │
    aggregator_node                          │
             │                               │
             ▼                               │
    validator_node                           │
             │                               │
             └──────────────► END ◄──────────┘
```

### Agent Roles

| Agent | Responsibility |
|-------|---------------|
| **Classifier** | Detects intent from user query; blocks off-topic requests |
| **Weather Agent** | ReAct agent using Open-Meteo MCP tools (forecast, air quality, geocoding) |
| **News Agent** | ReAct agent using news-aggregator MCP tools (HackerNews, GDELT, RSS) |
| **Aggregator** | Synthesizes weather + news outputs into a single coherent response |
| **Validator** | Reviews draft for relevance, hallucinations, and safety before delivery |

---

## Main Capabilities

- **Weather queries** — current conditions, hourly/daily forecasts, air quality, UV index
- **News queries** — HackerNews top stories, GDELT global news search, RSS feeds in 65+ languages
- **Mixed queries** — answer both weather and news in a single response
- **Off-topic rejection** — politely declines anything unrelated to weather or news (math, coding, general knowledge, etc.)
- **Session memory** — follow-up questions work within the same session (`MemorySaver` + `thread_id`)

---

## Technology Stack

| Component | Technology |
|-----------|-----------|
| Agent framework | [LangGraph](https://github.com/langchain-ai/langgraph) |
| LLM | Azure OpenAI via EPAM DIAL (`AzureChatOpenAI`) |
| Weather data | [Open-Meteo MCP](https://github.com/cmer81/open-meteo-mcp) (Node.js, stdio) |
| News data | [news-aggregator-mcp-server](https://github.com/AiAgentKarl/news-aggregator-mcp-server) (Python, uvx) |
| MCP integration | [langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) |
| Memory | LangGraph `MemorySaver` |
| Config | `pydantic-settings` |
| Python | 3.11+ |

---

## Prerequisites

1. **Python 3.11+**
2. **Node.js >= 22** — required for the Open-Meteo MCP server
   ```bash
   node --version   # should print v22.x or higher
   ```
3. **uv** — required for the news-aggregator MCP server
   ```bash
   curl -Ls https://astral.sh/uv/install.sh | sh
   uv --version
   ```
4. **Azure OpenAI credentials** (EPAM DIAL or direct Azure endpoint)

---

## How to Run

```bash
# 1. Clone / enter the project
cd task_3_weather_agent

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure credentials
cp .env.example .env
# Edit .env and fill in your Azure OpenAI values:
#   AZURE_OPENAI_ENDPOINT=...
#   AZURE_OPENAI_API_KEY=...
#   AZURE_OPENAI_DEPLOYMENT=...
#   AZURE_OPENAI_API_VERSION=...

# 5. Start the agent
python -m src.main
```

### Example session

```
Weather & News Agent
Type your question and press Enter.
Commands: 'exit' or 'quit' to stop, Ctrl+C to interrupt.

> What's the weather in Berlin today?

Berlin, Germany — Thursday May 7, 2026
Temperature: 14°C (feels like 12°C)
Conditions: Partly cloudy
Wind: 18 km/h NW | Humidity: 65%
Forecast: Rain expected Friday afternoon.

> Any tech news?

Top tech stories (May 7, 2026):
1. ...

> What is 2 + 2?

I'm sorry, I can only help with weather and news questions.
Feel free to ask me about current conditions, forecasts, or the latest news!

> exit
Goodbye!
```

---

## Evaluation

### Metric: Answer Relevance (1–5)

The primary evaluation metric is **Answer Relevance**, scored by an LLM judge:

| Score | Meaning |
|-------|---------|
| 5 | Perfectly relevant — directly and accurately addresses the query |
| 4 | Mostly relevant — minor gaps |
| 3 | Partially relevant — addresses part of the query |
| 2 | Barely relevant — significant errors or misses |
| 1 | Irrelevant — fails completely or harmful |

**Pass threshold:** score ≥ 3

### Dataset

13 test cases across 4 categories (`evaluation/dataset.json`):
- `weather` (4 cases) — forecast, air quality, temperature queries
- `news` (3 cases) — HackerNews, topic search, category news
- `mixed` (2 cases) — weather + news combined
- `off_topic` (4 cases) — must be politely declined

### Run the Evaluation

```bash
python -m evaluation.run_eval
```

Results are written to `results/evaluation_report.md`.

### Results

See [results/evaluation_report.md](results/evaluation_report.md) after running the evaluator.

---

## Project Structure

```
task_3_weather_agent/
├── spec/spec.md                  # Original requirements
├── tasks/                        # Sequential implementation task files
├── src/
│   ├── config.py                 # Pydantic Settings
│   ├── llm.py                    # AzureChatOpenAI singleton
│   ├── main.py                   # CLI entry point
│   ├── agents/
│   │   ├── weather.py            # Weather ReAct agent
│   │   ├── news.py               # News ReAct agent
│   │   ├── aggregator.py         # Response merger
│   │   └── validator.py          # Output quality checker
│   ├── mcp/
│   │   ├── client.py             # MCP client config
│   │   ├── weather_tools.py      # Open-Meteo tool loader
│   │   └── news_tools.py         # News tool loader
│   ├── memory/
│   │   └── session.py            # Session + thread_id
│   └── graph/
│       └── orchestrator.py       # LangGraph StateGraph
├── evaluation/
│   ├── dataset.json              # 13 test cases
│   ├── metrics.py                # LLM-as-judge scorer
│   ├── runner.py                 # Eval runner
│   └── run_eval.py               # CLI entry point
├── results/
│   └── evaluation_report.md      # Generated after eval run
├── .env.example
├── requirements.txt
└── pyproject.toml
```
