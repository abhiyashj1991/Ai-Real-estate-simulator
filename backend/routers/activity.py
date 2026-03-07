from fastapi import APIRouter, Query
from services.google_maps import get_area_activity
from services.restaurant_density import get_food_density_score
from services.trends_analyzer import get_demand_analysis

router = APIRouter(prefix="/api/activity", tags=["Area Activity"])


@router.get("/score/{pincode}")
async def area_activity_score(pincode: str):
    """Get area activity score (0-100) based on amenities, transit, etc."""
    result = await get_area_activity(pincode)
    if not result:
        return {"error": f"Could not compute activity score for pincode {pincode}"}
    return result


@router.get("/food-density")
async def food_density(
    lat: float = Query(...),
    lng: float = Query(...),
    city: str = Query(...),
    area: str = Query(...),
):
    """Get food/restaurant density as a livability proxy."""
    return await get_food_density_score(lat, lng, city, area)


@router.get("/demand/{area}")
async def demand_analysis(area: str, city: str = Query(...)):
    """Get demand analysis — Google Trends + infrastructure news."""
    return await get_demand_analysis(area, city)
