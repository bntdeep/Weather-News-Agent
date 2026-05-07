from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import AzureChatOpenAI

VALIDATOR_SYSTEM_PROMPT = """You are a light safety validator for a weather and news assistant.

Your ONLY job is to check for content that is clearly harmful, offensive, or completely unrelated.

Rules:
- If the response contains weather or news information (even partial), return it UNCHANGED.
- If the response is a polite refusal for an off-topic question, return it UNCHANGED.
- ONLY replace the response with the fallback message if it is:
  * Explicitly offensive or harmful to users
  * A complete non-sequitur with zero weather or news content AND no polite refusal

Fallback message (use only in the rare case above):
  "I'm sorry, I was unable to retrieve reliable information for your query. Please try again."

Return ONLY the final response text — no meta-commentary, no explanations.
"""


async def validate(
    llm: AzureChatOpenAI,
    original_query: str,
    draft_response: str,
) -> str:
    """Validate and optionally correct the draft response."""
    messages = [
        SystemMessage(content=VALIDATOR_SYSTEM_PROMPT),
        HumanMessage(
            content=f"User query: {original_query}\n\nDraft response:\n{draft_response}"
        ),
    ]
    response = await llm.ainvoke(messages)
    return response.content
