"""
Entry point: python -m src.main
"""
import asyncio
import sys

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver

from src.llm import llm
from src.memory.session import Session
from src.mcp.client import create_mcp_client
from src.mcp.news_tools import get_news_tools
from src.mcp.weather_tools import get_weather_tools
from src.graph.orchestrator import build_graph

BANNER = """
Weather & News Agent
Type your question and press Enter.
Commands: 'exit' or 'quit' to stop, Ctrl+C to interrupt.
"""


async def run() -> None:
    print(BANNER)

    session = Session()
    checkpointer = MemorySaver()

    print("Loading MCP tools...")
    mcp_client = create_mcp_client()
    all_tools = await mcp_client.get_tools()
    weather_tools = get_weather_tools(all_tools)
    news_tools = get_news_tools(all_tools)
    print(f"Ready. {len(weather_tools)} weather tools, {len(news_tools)} news tools loaded.\n")

    graph = build_graph(
        llm=llm,
        weather_tools=weather_tools,
        news_tools=news_tools,
        checkpointer=checkpointer,
    )

    config = session.get_config()

    while True:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break

        try:
            result = await graph.ainvoke(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
            )
            response = result.get("final_response", "")
            print(f"\n{response}")
        except Exception as exc:
            print(f"\nError: {exc}", file=sys.stderr)


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
