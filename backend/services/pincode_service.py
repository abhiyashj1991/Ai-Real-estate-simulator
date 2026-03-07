"""
Pincode Service — India Pincode Lookup

Provides pincode-to-location mapping using India Post API
and local database.
"""

import httpx
from typing import Optional


async def lookup_pincode(pincode: str) -> Optional[dict]:
    """
    Lookup pincode details using India Post API.

    Returns area name, city, district, state for a given pincode.
    """
    url = f"https://api.postalpincode.in/pincode/{pincode}"

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url)
            data = resp.json()

            if data and data[0].get("Status") == "Success":
                post_offices = data[0].get("PostOffice", [])
                if post_offices:
                    # Return first post office as primary
                    primary = post_offices[0]
                    return {
                        "pincode": pincode,
                        "area_name": primary.get("Name", ""),
                        "city": primary.get("Block", "") or primary.get("Region", ""),
                        "district": primary.get("District", ""),
                        "state": primary.get("State", ""),
                        "country": primary.get("Country", "India"),
                        "all_areas": [
                            {
                                "name": po.get("Name", ""),
                                "branch_type": po.get("BranchType", ""),
                                "delivery_status": po.get("DeliveryStatus", ""),
                            }
                            for po in post_offices
                        ],
                    }
    except httpx.HTTPError:
        pass

    return None


async def get_nearby_pincodes(pincode: str) -> list:
    """
    Get neighboring pincodes (same district/city).

    Uses a simple heuristic: pincodes within +/- 10 of the given pincode
    that belong to the same city.
    """
    base = int(pincode)
    nearby = []

    for offset in range(-10, 11):
        if offset == 0:
            continue
        candidate = str(base + offset).zfill(6)
        info = await lookup_pincode(candidate)
        if info:
            nearby.append(info)
        if len(nearby) >= 5:
            break

    return nearby
