from fastapi import APIRouter, Query
from services.price_analyzer import get_price_trend, compare_pincodes

router = APIRouter(prefix="/api/price", tags=["Price"])


@router.get("/trend/{pincode}")
async def price_trend(pincode: str):
    """Get price trend and history for a pincode."""
    trend = get_price_trend(pincode)
    if not trend:
        return {"error": f"No price data available for pincode {pincode}"}
    return trend


@router.get("/compare")
async def compare(pincodes: str = Query(..., description="Comma-separated pincodes")):
    """Compare price trends across multiple pincodes."""
    pincode_list = [p.strip() for p in pincodes.split(",")]
    return compare_pincodes(pincode_list)
