from langchain_core.tools import BaseTool

NEWS_TOOL_NAMES = {
    "get_hackernews_top",
    "get_hackernews_story",
    "get_hackernews_trending",
    "search_global_news",
    "get_news_timeline",
    "get_news_by_country",
    "get_trending_topics",
    "fetch_feed",
    "get_news_by_category",
    "search_rss_feeds",
    "list_feed_catalog",
}


def get_news_tools(all_tools: list[BaseTool]) -> list[BaseTool]:
    """Filter news-related tools from the full MCP tool list."""
    news = [t for t in all_tools if t.name in NEWS_TOOL_NAMES]
    if not news:
        news = [
            t for t in all_tools
            if "news" in t.name.lower()
            or "hackernews" in t.name.lower()
            or "feed" in t.name.lower()
        ]
    return news
