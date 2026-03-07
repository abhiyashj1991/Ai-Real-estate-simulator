"""
Swiggy/Zomato Restaurant Density — Footfall Proxy

Uses restaurant count and delivery availability as a proxy for
area population density, commercial activity, and livability.

Primary approach: Google Maps Places API (reliable)
Secondary approach: Zomato website scraping (supplementary)
"""

import re
import httpx
from bs4 import BeautifulSoup
from typing import Optional
from config import GOOGLE_MAPS_API_KEY
from services.proxy_manager import make_request


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
}


async def get_zomato_restaurant_count(city: str, area: str) -> Optional[dict]:
    """
    Get restaurant count from Zomato for an area.

    Scrapes the Zomato locality page to get restaurant count,
    cuisine diversity, and average rating.
    """
    city_slug = city.lower().replace(" ", "-")
    area_slug = area.lower().replace(" ", "-")
    url = f"https://www.zomato.com/{city_slug}/{area_slug}-restaurants"

    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return None

        soup = BeautifulSoup(resp.text, "lxml")

        # Try to extract restaurant count from page
        count_text = soup.select_one("[class*='result-count'], [class*='search-result']")
        restaurant_count = 0
        if count_text:
            match = re.search(r"(\d+)", count_text.get_text())
            if match:
                restaurant_count = int(match.group(1))

        # Count restaurant cards on page
        cards = soup.select("[class*='restaurant-card'], [class*='jumbo-tracker']")
        if cards and restaurant_count == 0:
            restaurant_count = len(cards)

        # Extract cuisines
        cuisines = set()
        cuisine_els = soup.select("[class*='cuisine'], [class*='sc-']")
        for el in cuisine_els:
            text = el.get_text(strip=True)
            if text and len(text) < 30:
                cuisines.add(text)

        # Extract ratings
        ratings = []
        rating_els = soup.select("[class*='rating']")
        for el in rating_els:
            match = re.search(r"(\d\.?\d?)", el.get_text())
            if match:
                try:
                    rating = float(match.group(1))
                    if 1 <= rating <= 5:
                        ratings.append(rating)
                except ValueError:
                    pass

        avg_rating = round(sum(ratings) / len(ratings), 1) if ratings else None

        return {
            "source": "zomato",
            "restaurant_count": restaurant_count,
            "cuisines": list(cuisines)[:20],
            "cuisine_diversity": len(cuisines),
            "avg_rating": avg_rating,
            "url": url,
        }

    except httpx.HTTPError:
        return None


async def get_swiggy_density(lat: float, lng: float) -> Optional[dict]:
    """
    Estimate restaurant density using Swiggy's API.

    Note: Swiggy's public API is limited. This uses their
    restaurant listing endpoint which may require periodic updates.
    """
    url = "https://www.swiggy.com/dapi/restaurants/list/v5"
    params = {
        "lat": lat,
        "lng": lng,
        "page_type": "DESKTOP_WEB_LISTING",
    }

    try:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            resp = await client.get(
                url,
                params=params,
                headers={
                    **HEADERS,
                    "Referer": "https://www.swiggy.com/",
                },
            )
            if resp.status_code != 200:
                return None

            data = resp.json()

            # Parse restaurant data from Swiggy's response
            restaurants = []
            cards = data.get("data", {}).get("cards", [])
            for card in cards:
                card_data = card.get("card", {}).get("card", {})
                if "gridElements" in card_data:
                    elements = card_data["gridElements"].get("infoWithStyle", {}).get("restaurants", [])
                    for elem in elements:
                        info = elem.get("info", {})
                        restaurants.append({
                            "name": info.get("name", ""),
                            "cuisines": info.get("cuisines", []),
                            "rating": info.get("avgRating"),
                            "delivery_time": info.get("sla", {}).get("deliveryTime"),
                            "cost_for_two": info.get("costForTwo", ""),
                        })

            all_cuisines = set()
            for r in restaurants:
                all_cuisines.update(r.get("cuisines", []))

            avg_delivery = None
            delivery_times = [r["delivery_time"] for r in restaurants if r.get("delivery_time")]
            if delivery_times:
                avg_delivery = round(sum(delivery_times) / len(delivery_times), 0)

            return {
                "source": "swiggy",
                "restaurant_count": len(restaurants),
                "cuisine_diversity": len(all_cuisines),
                "cuisines": list(all_cuisines)[:20],
                "avg_delivery_time_min": avg_delivery,
                "sample_restaurants": restaurants[:10],
            }

    except (httpx.HTTPError, KeyError):
        return None


async def get_food_density_score(lat: float, lng: float, city: str, area: str) -> dict:
    """
    Combined food/restaurant density analysis.

    Uses Google Maps (primary) + Zomato/Swiggy (secondary) to build
    a comprehensive picture of food delivery and dining activity.
    """
    # Primary: Google Maps restaurant count
    google_count = 0
    if GOOGLE_MAPS_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                resp = await client.get(
                    "https://maps.googleapis.com/maps/api/place/nearbysearch/json",
                    params={
                        "location": f"{lat},{lng}",
                        "radius": 3000,
                        "type": "restaurant",
                        "key": GOOGLE_MAPS_API_KEY,
                    },
                )
                data = resp.json()
                if data["status"] == "OK":
                    google_count = len(data.get("results", []))
        except httpx.HTTPError:
            pass

    # Secondary: Zomato
    zomato_data = await get_zomato_restaurant_count(city, area)

    # Secondary: Swiggy
    swiggy_data = await get_swiggy_density(lat, lng)

    # Composite score
    best_count = max(
        google_count,
        (zomato_data or {}).get("restaurant_count", 0),
        (swiggy_data or {}).get("restaurant_count", 0),
    )

    # Score: 0-100 based on restaurant density
    # Benchmark: 60+ restaurants = top score
    density_score = min(round((best_count / 60) * 100, 0), 100)

    # Delivery speed indicator from Swiggy
    delivery_speed = "N/A"
    if swiggy_data and swiggy_data.get("avg_delivery_time_min"):
        avg = swiggy_data["avg_delivery_time_min"]
        delivery_speed = "FAST" if avg < 25 else "MODERATE" if avg < 40 else "SLOW"

    return {
        "lat": lat,
        "lng": lng,
        "city": city,
        "area": area,
        "restaurant_count_google": google_count,
        "restaurant_count_zomato": (zomato_data or {}).get("restaurant_count", 0),
        "restaurant_count_swiggy": (swiggy_data or {}).get("restaurant_count", 0),
        "best_estimate": best_count,
        "density_score": density_score,
        "cuisine_diversity": max(
            (zomato_data or {}).get("cuisine_diversity", 0),
            (swiggy_data or {}).get("cuisine_diversity", 0),
        ),
        "delivery_speed": delivery_speed,
        "zomato_details": zomato_data,
        "swiggy_details": swiggy_data,
    }
