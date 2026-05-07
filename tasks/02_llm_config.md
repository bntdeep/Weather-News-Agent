# Task 02 — LLM Configuration

## Goal
Create a lazily-initialized `AzureChatOpenAI` singleton importable as `from src.llm import llm`.

## Files to create/edit
- `src/llm.py`

## Implementation notes
- Use `@lru_cache(maxsize=1)` on a `get_llm()` factory
- Expose module-level `llm = get_llm()` so agents can do `from src.llm import llm`
- Read all credentials from `src.config.settings`
- Temperature 0.3 for main agent, expose a separate `get_eval_llm()` for evaluation (same model, temperature 0)

## Acceptance criteria
- `from src.llm import llm` imports without error (given valid `.env`)
- No credentials hardcoded
