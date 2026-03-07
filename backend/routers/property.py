from fastapi import APIRouter, Query
from services.property_scraper import get_property_listings, compute_buy_vs_rent

router = APIRouter(prefix="/api/property", tags=["Property"])


@router.get("/listings/{pincode}")
async def listings(
    pincode: str,
    city: str = Query(..., description="City name"),
    listing_type: str = Query("sale", description="sale or rent"),
):
    """Get property listings for a pincode."""
    results = await get_property_listings(city, pincode, listing_type)
    return {
        "pincode": pincode,
        "city": city,
        "listing_type": listing_type,
        "count": len(results),
        "listings": results,
    }


@router.get("/buy-vs-rent")
async def buy_vs_rent(
    property_price: float = Query(..., description="Property price in INR"),
    monthly_rent: float = Query(..., description="Monthly rent in INR"),
    appreciation_pct: float = Query(5.0, description="Expected annual appreciation %"),
    investment_return_pct: float = Query(10.0, description="Expected investment return %"),
    years: int = Query(20, description="Time horizon in years"),
):
    """Buy vs Rent analysis — which is more economical?"""
    return compute_buy_vs_rent(
        property_price, monthly_rent, appreciation_pct, investment_return_pct, years
    )
