"""
Google Trends + News Integration — Demand Signal Analysis

Uses Google Trends to gauge search interest for an area,
and News API for infrastructure development signals.
"""

import httpx
from pytrends.request import TrendReq
from datetime import datetime, timedelta
from typing import Optional
from config import NEWS_API_KEY


def get_google_trends(area_name: str, city: str, timeframe: str = "today 12-m") -> Optional[dict]:
    """
    Get Google Trends interest for a real estate area.

    Args:
        area_name: Area/locality name (e.g., 'Whitefield', 'Bandra')
        city: City name (e.g., 'Bangalore', 'Mumbai')
        timeframe: Trends timeframe (default: last 12 months)
    """
    try:
        pytrends = TrendReq(hl="en-IN", tz=330)  # IST offset

        # Search for area-specific real estate queries
        keywords = [
            f"{area_name} property",
            f"{area_name} flat",
            f"{city} real estate",
        ]
        # Limit to 5 keywords max
        keywords = keywords[:5]

        pytrends.build_payload(keywords, cat=0, timeframe=timeframe, geo="IN")

        # Interest over time
        interest_df = pytrends.interest_over_time()

        if interest_df.empty:
            return None

        # Calculate trend direction
        monthly_data = []
        for col in keywords:
            if col in interest_df.columns:
                values = interest_df[col].tolist()
                dates = interest_df.index.tolist()

                for i, (d, v) in enumerate(zip(dates, values)):
                    monthly_data.append({
                        "date": d.strftime("%Y-%m-%d"),
                        "keyword": col,
                        "interest": int(v),
                    })

        # Trend analysis on primary keyword
        primary = keywords[0]
        if primary in interest_df.columns:
            values = interest_df[primary].tolist()
            first_half_avg = sum(values[: len(values) // 2]) / max(len(values) // 2, 1)
            second_half_avg = sum(values[len(values) // 2 :]) / max(len(values) // 2, 1)

            if first_half_avg > 0:
                trend_pct = ((second_half_avg - first_half_avg) / first_half_avg) * 100
            else:
                trend_pct = 0

            current_interest = values[-1] if values else 0
            peak_interest = max(values) if values else 0
        else:
            trend_pct = 0
            current_interest = 0
            peak_interest = 0

        # Related queries
        try:
            related = pytrends.related_queries()
            related_keywords = []
            if primary in related and related[primary]["rising"] is not None:
                for _, row in related[primary]["rising"].head(5).iterrows():
                    related_keywords.append(row["query"])
        except Exception:
            related_keywords = []

        return {
            "area": area_name,
            "city": city,
            "current_interest": current_interest,
            "peak_interest": peak_interest,
            "trend_direction": "RISING" if trend_pct > 10 else "STABLE" if trend_pct > -10 else "DECLINING",
            "trend_change_pct": round(trend_pct, 1),
            "demand_signal": "HIGH" if current_interest > 70 else "MEDIUM" if current_interest > 40 else "LOW",
            "monthly_data": monthly_data,
            "related_searches": related_keywords,
        }

    except Exception as e:
        return {"error": str(e), "area": area_name, "city": city}


async def get_infrastructure_news(area_name: str, city: str, days: int = 90) -> list:
    """
    Fetch recent infrastructure and development news for an area.

    Uses NewsAPI to find relevant articles about metro, highway,
    IT park, airport, and other development announcements.
    """
    if not NEWS_API_KEY:
        return []

    from_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

    search_queries = [
        f"{area_name} {city} metro",
        f"{area_name} {city} infrastructure",
        f"{area_name} {city} development project",
        f"{city} real estate growth",
    ]

    all_articles = []

    async with httpx.AsyncClient(timeout=30) as client:
        for query in search_queries:
            try:
                resp = await client.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        "q": query,
                        "from": from_date,
                        "sortBy": "relevancy",
                        "language": "en",
                        "pageSize": 5,
                        "apiKey": NEWS_API_KEY,
                    },
                )
                data = resp.json()
                if data.get("status") == "ok":
                    for article in data.get("articles", []):
                        all_articles.append({
                            "title": article.get("title", ""),
                            "description": article.get("description", ""),
                            "source": article.get("source", {}).get("name", ""),
                            "url": article.get("url", ""),
                            "published_at": article.get("publishedAt", ""),
                            "search_query": query,
                        })
            except httpx.HTTPError:
                continue

    # Deduplicate by title
    seen_titles = set()
    unique_articles = []
    for article in all_articles:
        if article["title"] not in seen_titles:
            seen_titles.add(article["title"])
            unique_articles.append(article)

    # Categorize articles
    infra_keywords = {
        "metro": "TRANSIT",
        "highway": "ROAD",
        "flyover": "ROAD",
        "airport": "AIRPORT",
        "it park": "IT_HUB",
        "sez": "IT_HUB",
        "mall": "COMMERCIAL",
        "hospital": "HEALTHCARE",
        "school": "EDUCATION",
        "university": "EDUCATION",
    }

    for article in unique_articles:
        text = (article["title"] + " " + (article["description"] or "")).lower()
        article["categories"] = [
            cat for keyword, cat in infra_keywords.items() if keyword in text
        ]

    return unique_articles[:20]  # top 20 articles


async def get_demand_analysis(area_name: str, city: str) -> dict:
    """Combined demand analysis: trends + news."""
    trends = get_google_trends(area_name, city)
    news = await get_infrastructure_news(area_name, city)

    # Infrastructure score based on news volume and categories
    infra_categories = set()
    for article in news:
        infra_categories.update(article.get("categories", []))

    infra_score = min(len(infra_categories) * 15 + len(news) * 2, 100)

    return {
        "area": area_name,
        "city": city,
        "search_trends": trends,
        "infrastructure_news": news,
        "infrastructure_score": infra_score,
        "infrastructure_categories": list(infra_categories),
        "overall_demand": "HIGH" if (trends and trends.get("demand_signal") == "HIGH") or infra_score > 60
        else "MEDIUM" if infra_score > 30
        else "LOW",
    }
