"""
LangGraph StateGraph orchestrator.

Flow:
  classify_intent
    → "weather"   → weather_node → aggregator_node → validator_node → END
    → "news"      → news_node    → aggregator_node → validator_node → END
    → "mixed"     → weather_node → news_node → aggregator_node → validator_node → END
    → "off_topic" → decline_node → END
"""
from __future__ import annotations

from typing import Annotated, Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_openai import AzureChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict

from src.agents.aggregator import aggregate
from src.agents.news import create_news_agent
from src.agents.validator import validate
from src.agents.weather import create_weather_agent

DECLINE_MESSAGE = (
    "I'm sorry, I can only help with weather and news questions. "
    "Feel free to ask me about current conditions, forecasts, or the latest news!"
)

INTENT_SYSTEM_PROMPT = """You are an intent classifier for a weather and news assistant.

Classify the user's message into exactly one of these categories:
- "weather"   — the query is about weather, forecasts, temperature, air quality, etc.
- "news"      — the query is about news, current events, articles, or trending topics
- "mixed"     — the query asks about both weather AND news
- "off_topic" — the query is unrelated to weather or news (math, coding, general knowledge, etc.)

Respond with ONLY the category word, nothing else.
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    intent: str
    weather_output: str
    news_output: str
    final_response: str


def build_graph(
    llm: AzureChatOpenAI,
    weather_tools: list[BaseTool],
    news_tools: list[BaseTool],
    checkpointer: MemorySaver,
) -> Any:
    # Sub-agents are stateless (no checkpointer) — only the main graph has memory
    weather_agent = create_weather_agent(llm, weather_tools)
    news_agent = create_news_agent(llm, news_tools)

    # ------------------------------------------------------------------ nodes

    async def classify_intent(state: AgentState) -> dict:
        last_human = next(
            (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            "",
        )
        response = await llm.ainvoke([
            SystemMessage(content=INTENT_SYSTEM_PROMPT),
            HumanMessage(content=last_human),
        ])
        intent = response.content.strip().lower()
        if intent not in {"weather", "news", "mixed", "off_topic"}:
            intent = "off_topic"
        # Reset per-turn outputs so stale data from previous turns is not reused
        return {"intent": intent, "weather_output": "", "news_output": ""}

    async def weather_node(state: AgentState) -> dict:
        last_human = next(
            (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            "",
        )
        result = await weather_agent.ainvoke(
            {"messages": [HumanMessage(content=last_human)]}
        )
        output = result["messages"][-1].content if result["messages"] else ""
        return {"weather_output": output}

    async def news_node(state: AgentState) -> dict:
        last_human = next(
            (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            "",
        )
        result = await news_agent.ainvoke(
            {"messages": [HumanMessage(content=last_human)]}
        )
        output = result["messages"][-1].content if result["messages"] else ""
        return {"news_output": output}

    async def aggregator_node(state: AgentState) -> dict:
        last_human = next(
            (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            "",
        )
        aggregated = await aggregate(
            llm=llm,
            original_query=last_human,
            weather_output=state.get("weather_output", ""),
            news_output=state.get("news_output", ""),
        )
        return {"final_response": aggregated}

    async def validator_node(state: AgentState) -> dict:
        last_human = next(
            (m.content for m in reversed(state["messages"]) if isinstance(m, HumanMessage)),
            "",
        )
        validated = await validate(
            llm=llm,
            original_query=last_human,
            draft_response=state.get("final_response", ""),
        )
        return {
            "final_response": validated,
            "messages": [AIMessage(content=validated)],
        }

    async def decline_node(state: AgentState) -> dict:
        return {
            "final_response": DECLINE_MESSAGE,
            "messages": [AIMessage(content=DECLINE_MESSAGE)],
        }

    # ------------------------------------------------------------------ routing

    def route_intent(state: AgentState) -> str:
        return state["intent"]

    def route_after_weather(state: AgentState) -> str:
        if state["intent"] == "mixed":
            return "news_node"
        return "aggregator_node"

    # ------------------------------------------------------------------ graph

    graph = StateGraph(AgentState)
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("weather_node", weather_node)
    graph.add_node("news_node", news_node)
    graph.add_node("aggregator_node", aggregator_node)
    graph.add_node("validator_node", validator_node)
    graph.add_node("decline_node", decline_node)

    graph.set_entry_point("classify_intent")

    graph.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "weather": "weather_node",
            "news": "news_node",
            "mixed": "weather_node",
            "off_topic": "decline_node",
        },
    )

    graph.add_conditional_edges(
        "weather_node",
        route_after_weather,
        {
            "news_node": "news_node",
            "aggregator_node": "aggregator_node",
        },
    )

    graph.add_edge("news_node", "aggregator_node")
    graph.add_edge("aggregator_node", "validator_node")
    graph.add_edge("validator_node", END)
    graph.add_edge("decline_node", END)

    return graph.compile(checkpointer=checkpointer)
