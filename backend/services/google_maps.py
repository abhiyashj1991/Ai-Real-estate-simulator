"""
Google Maps Places API — Area Activity Scoring

Fetches nearby places by category for a given lat/lng (derived from pincode)
to build a composite "Area Activity Score".
"""

import httpx
from typing import Optional
from config import GOOGLE_MAPS_API_KEY

BASE_URL = "https://maps.googleapis.com/maps/api/place"
GEOCODE_URL = "https://maps.googleapis.com/maps/api/geocode/json"

# Place types to search and their weights for scoring
PLACE_CATEGORIES = {
    "restaurant": {"weight": 0.20, "label": "Restaurants"},
    "atm": {"weight": 0.10, "label": "ATMs"},
    "bank": {"weight": 0.10, "label": "Banks"},
    "school": {"weight": 0.15, "label": "Schools"},
    "hospital": {"weight": 0.15, "label": "Hospitals"},
    "grocery_or_supermarket": {"weight": 0.10, "label": "Grocery Stores"},
    "transit_station": {"weight": 0.20, "label": "Transit Stations"},
}

# Benchmarks — average counts in a well-developed urban area (used for normalization)
BENCHMARKS = {
    "restaurant": 60,
    "atm": 20,
    "bank": 15,
    "school": 15,
    "hospital": 10,
    "grocery_or_supermarket": 20,
    "transit_station": 10,
}


async def geocode_pincode(pincode: str) -> Optional[dict]:
    """Convert Indian pincode to lat/lng using Google Geocoding API."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            GEOCODE_URL,
            params={
                "address": f"{pincode}, India",
                "key": GOOGLE_MAPS_API_KEY,
            },
        )
        data = resp.json()
        if data["status"] == "OK" and data["results"]:
            location = data["results"][0]["geometry"]["location"]
            formatted = data["results"][0].get("formatted_address", "")
            return {
                "lat": location["lat"],
                "lng": location["lng"],
                "formatted_address": formatted,
            }
    return None


async def fetch_nearby_places(lat: float, lng: float, place_type: str, radius: int = 3000) -> list:
    """Fetch nearby places of a given type within radius (meters)."""
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{BASE_URL}/nearbysearch/json",
            params={
                "location": f"{lat},{lng}",
                "radius": radius,
                "type": place_type,
                "key": GOOGLE_MAPS_API_KEY,
            },
        )
        data = resp.json()
        if data["status"] == "OK":
            return data.get("results", [])
    return []


async def get_area_activity(pincode: str, radius: int = 3000) -> Optional[dict]:
    """
    Get area activity data for a pincode.

    Returns counts of each place category + a composite score (0-100).
    """
    geo = await geocode_pincode(pincode)
    if not geo:
        return None

    lat, lng = geo["lat"], geo["lng"]
    counts = {}

    for place_type in PLACE_CATEGORIES:
        places = await fetch_nearby_places(lat, lng, place_type, radius)
        counts[place_type] = len(places)

    # Calculate composite score (0-100)
    score = 0.0
    for place_type, config in PLACE_CATEGORIES.items():
        count = counts.get(place_type, 0)
        benchmark = BENCHMARKS[place_type]
        # Normalize: count / benchmark, capped at 1.0
        normalized = min(count / benchmark, 1.0) if benchmark > 0 else 0
        score += normalized * config["weight"] * 100

    return {
        "pincode": pincode,
        "lat": lat,
        "lng": lng,
        "formatted_address": geo["formatted_address"],
        "restaurant_count": counts.get("restaurant", 0),
        "atm_count": counts.get("atm", 0),
        "bank_count": counts.get("bank", 0),
        "school_count": counts.get("school", 0),
        "hospital_count": counts.get("hospital", 0),
        "grocery_count": counts.get("grocery_or_supermarket", 0),
        "transit_count": counts.get("transit_station", 0),
        "overall_score": round(score, 1),
        "category_details": {
            cfg["label"]: {
                "count": counts.get(ptype, 0),
                "benchmark": BENCHMARKS[ptype],
                "score_contribution": round(
                    min(counts.get(ptype, 0) / BENCHMARKS[ptype], 1.0) * cfg["weight"] * 100, 1
                ),
            }
            for ptype, cfg in PLACE_CATEGORIES.items()
        },
    }
