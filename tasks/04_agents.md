# Task 04 — Specialized Agents

## Goal
Implement the four agents that form the processing pipeline.

## Files to create
- `src/agents/weather.py` — ReAct agent with Open-Meteo tools
- `src/agents/news.py` — ReAct agent with news-aggregator tools
- `src/agents/aggregator.py` — combines outputs from weather + news agents
- `src/agents/validator.py` — validates output quality and safety

## Agent details

### Weather Agent (`src/agents/weather.py`)
- Tools: weather_forecast, geocoding, air_quality (from Open-Meteo MCP)
- System prompt: focused on interpreting weather data and presenting it clearly
- Uses `create_react_agent(model=llm, tools=weather_tools, prompt=system_prompt)`

### News Agent (`src/agents/news.py`)
- Tools: get_hackernews_top, search_global_news, get_news_by_category (from news-aggregator MCP)
- System prompt: focused on finding and summarizing relevant news

### Aggregator Agent (`src/agents/aggregator.py`)
- No tools (pure synthesis)
- Receives weather_output and/or news_output, produces a single coherent response
- System prompt: merge info naturally, cite sources, be concise

### Validator Agent (`src/agents/validator.py`)
- No tools (pure validation)
- Checks: relevance to original query, no hallucinated facts, no harmful content
- If invalid: returns corrected/safe version or flags it
- Output is always the final user-facing response

## Acceptance criteria
- Each agent can be instantiated independently
- System prompts enforce domain-specific behavior
