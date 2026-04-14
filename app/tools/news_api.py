"""
app/tools/news_api.py
Fetch and summarise recent news articles via NewsAPI.org (free tier).

Triggers when the query contains keywords: news, latest, trend, market, recent.
"""
from __future__ import annotations
import re
from typing import List

import requests

from app import config
from app.tools.base import BaseTool, ToolResult

_TRIGGER_WORDS = re.compile(
    r"\b(news|latest|trend|market|recent|current|2024|2025)\b", re.IGNORECASE
)
_NEWSAPI_URL = "https://newsapi.org/v2/everything"


class NewsAPITool(BaseTool):
    name = "news_api"

    def should_run(self, query: str) -> bool:
        return bool(_TRIGGER_WORDS.search(query)) and bool(config.NEWS_API_KEY)

    def run(self, query: str) -> ToolResult:
        # Extract a short keyword from the query (first 5 words)
        keyword = " ".join(query.split()[:5])

        params = {
            "q": keyword,
            "apiKey": config.NEWS_API_KEY,
            "pageSize": 5,
            "sortBy": "relevancy",
            "language": "en",
        }

        try:
            resp = requests.get(_NEWSAPI_URL, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            articles = data.get("articles", [])
            if not articles:
                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    summary="No recent news articles found for this topic.",
                )

            lines: List[str] = []
            for art in articles[:5]:
                title = art.get("title", "No title")
                source = art.get("source", {}).get("name", "Unknown")
                description = art.get("description") or ""
                lines.append(f"• [{source}] {title}: {description[:150]}")

            summary = "Recent news insights:\n" + "\n".join(lines)
            return ToolResult(
                tool_name=self.name,
                success=True,
                summary=summary,
                raw_data=articles,
            )

        except requests.RequestException as exc:
            return ToolResult(
                tool_name=self.name,
                success=False,
                summary="News data unavailable at this time.",
                error=str(exc),
            )
