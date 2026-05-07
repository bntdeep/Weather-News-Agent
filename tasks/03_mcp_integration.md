# Task 03 — MCP Integration

## Goal
Implement the MCP client module that loads Open-Meteo and News Aggregator tools via `langchain-mcp-adapters`.

## Files to create
- `src/mcp/client.py` — `MultiServerMCPClient` config and async context manager
- `src/mcp/weather_tools.py` — loads and returns Open-Meteo MCP tools
- `src/mcp/news_tools.py` — loads and returns News Aggregator MCP tools

## MCP server configs

### Weather (Open-Meteo)
```json
{
  "command": "npx",
  "args": ["-y", "-p", "open-meteo-mcp-server", "open-meteo-mcp-server"],
  "transport": "stdio"
}
```

### News (news-aggregator-mcp-server)
```json
{
  "command": "uvx",
  "args": ["news-aggregator-mcp-server"],
  "transport": "stdio"
}
```

## Prerequisites
- Node.js >= 22 installed (`node --version`)
- `uv` installed (`uv --version`)

## Acceptance criteria
- `client.get_tools()` returns non-empty lists for both servers
- Tools are properly typed as LangChain `BaseTool` objects
