from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import AzureChatOpenAI

AGGREGATOR_SYSTEM_PROMPT = """You are a response aggregator assistant.

You receive outputs from weather and/or news specialist agents and combine them
into a single, coherent, well-structured response for the user.

Rules:
- Merge information naturally — do not just concatenate blocks of text
- Remove redundancy; present each piece of information once
- Maintain a neutral, informative tone
- If only weather data is provided, present only weather
- If only news data is provided, present only news
- If both are provided, present weather first, then news, with a clear separator
- Keep the response concise — aim for under 300 words unless detail is needed
"""


async def aggregate(
    llm: AzureChatOpenAI,
    original_query: str,
    weather_output: str,
    news_output: str,
) -> str:
    """Merge weather and/or news outputs into a single user-facing response."""
    parts = []
    if weather_output:
        parts.append(f"[Weather data]\n{weather_output}")
    if news_output:
        parts.append(f"[News data]\n{news_output}")

    combined = "\n\n".join(parts)
    messages = [
        SystemMessage(content=AGGREGATOR_SYSTEM_PROMPT),
        HumanMessage(
            content=f"User asked: {original_query}\n\nData to aggregate:\n{combined}"
        ),
    ]
    response = await llm.ainvoke(messages)
    return response.content
