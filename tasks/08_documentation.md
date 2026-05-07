# Task 08 — Documentation

## Goal
Write the project README covering all required sections from the spec.

## File to create
- `README.md`

## Required sections

### 1. Architecture
- Mermaid diagram of the agent graph
- Description of each agent's role

### 2. Main Capabilities
- Weather queries (current, forecast, air quality)
- News queries (HackerNews, GDELT, RSS feeds)
- Mixed queries
- Off-topic rejection
- Session memory (follow-up questions)

### 3. Technology Stack
| Component | Technology |
|---|---|
| Agent framework | LangGraph |
| LLM | Azure OpenAI (EPAM DIAL) |
| Weather data | Open-Meteo MCP |
| News data | news-aggregator MCP |
| Memory | LangGraph MemorySaver |
| MCP integration | langchain-mcp-adapters |

### 4. How to Execute
- Prerequisites (Node.js, uv, Python 3.11+)
- `cp .env.example .env` and fill credentials
- `pip install -r requirements.txt`
- `python -m src.main`

### 5. Evaluation Execution + Results
- How to run: `python -m evaluation.run_eval`
- Link to `results/evaluation_report.md`
- Summary of results

## Acceptance criteria
- README is clear enough to onboard a new developer in < 5 minutes
- All commands are copy-pasteable and working
