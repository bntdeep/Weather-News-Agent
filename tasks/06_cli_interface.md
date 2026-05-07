# Task 06 — CLI Interface

## Goal
Implement the terminal input loop that drives the agent session.

## Files to create/edit
- `src/main.py`
- `src/memory/session.py`

## Behavior
- Print a short welcome header on startup
- Read user input line by line (`input("> ")`)
- Send each message to the orchestrator graph with the session `thread_id`
- Print the agent's response
- On `exit`, `quit`, or Ctrl+C — print a goodbye and exit cleanly
- No rich formatting, no animations — plain text output

## Session management (`src/memory/session.py`)
- Generate a `thread_id = str(uuid4())` once per process start
- Expose `get_config()` returning `{"configurable": {"thread_id": thread_id}}`

## MCP lifecycle
- Open `MultiServerMCPClient` once at startup (async context manager)
- Pass tools into agent/graph construction
- Close on exit

## Acceptance criteria
- `python -m src.main` starts a working chat loop
- Session continuity: "what about tomorrow?" after asking about today's weather works
- Ctrl+C exits gracefully without traceback
