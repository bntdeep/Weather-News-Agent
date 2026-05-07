from langchain_mcp_adapters.client import MultiServerMCPClient

MCP_SERVER_CONFIG = {
    "open-meteo": {
        "command": "npx",
        "args": ["-y", "-p", "open-meteo-mcp-server", "open-meteo-mcp-server"],
        "transport": "stdio",
        # Redirect npm cache to a user-writable path (avoids EACCES if system cache is root-owned)
        "env": {"npm_config_cache": "/tmp/npm-cache-weather-agent"},
    },
    "news-aggregator": {
        "command": "uvx",
        "args": ["--from", "news-aggregator-mcp-server", "news-aggregator-server"],
        "transport": "stdio",
    },
}


def create_mcp_client() -> MultiServerMCPClient:
    """Return a configured MCP client (use as async context manager)."""
    return MultiServerMCPClient(MCP_SERVER_CONFIG)
