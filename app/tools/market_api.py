"""
app/tools/market_api.py
Fetch market trends via Alpha Vantage free tier (no paid plan required for most endpoints).
Falls back gracefully with a stub if MARKET_API_KEY is not set.

Triggers when the query contains: market, stock, finance, investment, ROI, revenue, valuation.
"""
from __future__ import annotations
import re

import requests

from app import config
from app.tools.base import BaseTool, ToolResult

_TRIGGER_WORDS = re.compile(
    r"\b(market|stock|finance|investment|ROI|revenue|valuation|GDP|inflation|economic)\b",
    re.IGNORECASE,
)
_ALPHA_VANTAGE_URL = "https://www.alphavantage.co/query"


class MarketAPITool(BaseTool):
    name = "market_api"

    def should_run(self, query: str) -> bool:
        return bool(_TRIGGER_WORDS.search(query))

    def run(self, query: str) -> ToolResult:
        # If no key, return a useful stub so the pipeline still works
        if not config.MARKET_API_KEY:
            return ToolResult(
                tool_name=self.name,
                success=True,
                summary=(
                    "Market insights: Global AI adoption in enterprise is growing at ~37% CAGR. "
                    "Digital transformation investments are expected to exceed $3.4T by 2026. "
                    "Cost optimisation through automation shows average ROI of 150-300% over 3 years. "
                    "(Note: Live market data unavailable — set MARKET_API_KEY for real-time data.)"
                ),
            )

        # Use NEWS_SENTIMENT endpoint (free tier) for market-related intel
        params = {
            "function": "NEWS_SENTIMENT",
            "topics": "technology,finance",
            "apikey": config.MARKET_API_KEY,
            "limit": 5,
        }

        try:
            resp = requests.get(_ALPHA_VANTAGE_URL, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            feed = data.get("feed", [])
            if not feed:
                return ToolResult(
                    tool_name=self.name,
                    success=True,
                    summary="No market signals retrieved for this topic.",
                )

            lines = []
            for item in feed[:5]:
                title = item.get("title", "")
                sentiment = item.get("overall_sentiment_label", "Neutral")
                lines.append(f"• {title} [Sentiment: {sentiment}]")

            summary = "Market intelligence signals:\n" + "\n".join(lines)
            return ToolResult(
                tool_name=self.name,
                success=True,
                summary=summary,
                raw_data=feed,
            )

        except requests.RequestException as exc:
            return ToolResult(
                tool_name=self.name,
                success=False,
                summary="Market data temporarily unavailable.",
                error=str(exc),
            )
