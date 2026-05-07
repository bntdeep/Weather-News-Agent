# Task 05 — Orchestrator Graph

## Goal
Build the LangGraph `StateGraph` that wires the agents into a single execution pipeline with intent routing.

## Files to create
- `src/graph/orchestrator.py`

## Graph nodes
1. `classify_intent` — LLM call that classifies query as: `weather`, `news`, `mixed`, `off_topic`
2. `weather_node` — invokes Weather Agent
3. `news_node` — invokes News Agent
4. `aggregator_node` — invokes Aggregator Agent
5. `validator_node` — invokes Validator Agent
6. `decline_node` — returns polite decline message (no LLM call needed)

## Routing logic
```
classify_intent
  → "weather"    → weather_node → aggregator_node → validator_node → END
  → "news"       → news_node    → aggregator_node → validator_node → END
  → "mixed"      → weather_node + news_node (parallel) → aggregator_node → validator_node → END
  → "off_topic"  → decline_node → END
```

## State schema
```python
class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    intent: str
    weather_output: str
    news_output: str
    final_response: str
```

## Memory
- `MemorySaver()` checkpointer on the compiled graph
- `thread_id` per user session (from `src/memory/session.py`)

## Acceptance criteria
- Off-topic queries never reach weather/news agents
- Mixed queries run both agents
- Session memory persists across turns within the same `thread_id`
