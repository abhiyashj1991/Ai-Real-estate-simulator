from fastapi import APIRouter
from services.pincode_service import lookup_pincode, get_nearby_pincodes

router = APIRouter(prefix="/api/pincode", tags=["Pincode"])


@router.get("/{pincode}")
async def get_pincode_info(pincode: str):
    """Lookup pincode details — area, city, district, state."""
    info = await lookup_pincode(pincode)
    if not info:
        return {"error": f"Pincode {pincode} not found"}
    return info


@router.get("/{pincode}/nearby")
async def get_nearby(pincode: str):
    """Get nearby pincodes in the same area."""
    nearby = await get_nearby_pincodes(pincode)
    return {"pincode": pincode, "nearby": nearby}
