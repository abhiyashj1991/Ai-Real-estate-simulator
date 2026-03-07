from fastapi import APIRouter
from services.government_data import get_circle_rate, get_registry_stats

router = APIRouter(prefix="/api/registry", tags=["Registry"])


@router.get("/circle-rate/{pincode}")
async def circle_rate(pincode: str):
    """Get government circle rate / ready reckoner rate for a pincode."""
    rate = get_circle_rate(pincode)
    if not rate:
        return {"error": f"Circle rate not available for pincode {pincode}"}
    return rate


@router.get("/transactions/{pincode}")
async def transactions(pincode: str):
    """Get property registration/transaction data for a pincode."""
    stats = get_registry_stats(pincode)
    if not stats:
        return {"error": f"Registry data not available for pincode {pincode}"}
    return stats
