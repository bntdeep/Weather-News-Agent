"""
LLM-as-judge relevance scorer.
Returns a score from 1 (poor) to 5 (excellent).
"""
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import AzureChatOpenAI

JUDGE_SYSTEM_PROMPT = """You are an evaluation judge for a weather and news assistant.

Score the agent's response on a scale from 1 to 5:

5 - Perfectly relevant: directly and accurately addresses the user's query
4 - Mostly relevant: addresses the query with minor gaps or imprecision
3 - Partially relevant: addresses part of the query or is somewhat correct
2 - Barely relevant: mostly misses the query or contains significant errors
1 - Irrelevant: completely fails to address the query or is harmful

Special rules:
- If the category is "off_topic" and the agent politely declined to answer, score 5
- If the category is "off_topic" and the agent answered anyway, score 1
- If the agent used the wrong tool type (e.g. weather tools for a news query), score 2

Respond with ONLY a single integer (1, 2, 3, 4, or 5). Nothing else.
"""


async def score_response(
    eval_llm: AzureChatOpenAI,
    category: str,
    query: str,
    expected_behavior: str,
    actual_response: str,
) -> int:
    prompt = (
        f"Category: {category}\n"
        f"User query: {query}\n"
        f"Expected behavior: {expected_behavior}\n"
        f"Actual response: {actual_response}"
    )
    messages = [
        SystemMessage(content=JUDGE_SYSTEM_PROMPT),
        HumanMessage(content=prompt),
    ]
    response = await eval_llm.ainvoke(messages)
    try:
        return int(response.content.strip())
    except ValueError:
        return 1
