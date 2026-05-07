from langchain_core.tools import BaseTool

WEATHER_TOOL_NAMES = {
    "weather_forecast",
    "geocoding",
    "air_quality",
    "weather_archive",
    "elevation",
}


def get_weather_tools(all_tools: list[BaseTool]) -> list[BaseTool]:
    """Filter weather-related tools from the full MCP tool list."""
    weather = [t for t in all_tools if t.name in WEATHER_TOOL_NAMES]
    if not weather:
        weather = [
            t for t in all_tools
            if "meteo" in t.name.lower()
            or "weather" in t.name.lower()
            or "geocod" in t.name.lower()
        ]
    return weather
