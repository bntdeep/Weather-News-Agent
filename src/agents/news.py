from langchain_core.tools import BaseTool
from langchain_openai import AzureChatOpenAI
from langgraph.prebuilt import create_react_agent

NEWS_SYSTEM_PROMPT = """You are a news specialist assistant.

Your ONLY job is to answer questions about:
- Current and recent news stories
- Tech news, AI news, science, business, and global events
- Trending topics worldwide
- News from specific countries or categories

Use the available tools to retrieve real, current news articles.
Always cite the source and publication time when available.
Summarize each article briefly. Do not fabricate stories or details.
Present 3-5 relevant items unless the user asks for more or fewer.
"""


def create_news_agent(llm: AzureChatOpenAI, tools: list[BaseTool]):
    return create_react_agent(
        model=llm,
        tools=tools,
        prompt=NEWS_SYSTEM_PROMPT,
    )
