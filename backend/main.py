from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db.database import init_db
from routers import pincode, price, property, registry, activity, calculator

app = FastAPI(
    title="AI Real Estate Simulator - India",
    description="Micro-area real estate intelligence by pincode",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(pincode.router)
app.include_router(price.router)
app.include_router(property.router)
app.include_router(registry.router)
app.include_router(activity.router)
app.include_router(calculator.router)


@app.on_event("startup")
async def startup():
    init_db()


@app.get("/")
async def root():
    return {
        "name": "AI Real Estate Simulator",
        "version": "1.0.0",
        "endpoints": {
            "pincode_lookup": "/api/pincode/{pincode}",
            "price_trend": "/api/price/trend/{pincode}",
            "price_compare": "/api/price/compare?pincodes=560066,560103",
            "property_listings": "/api/property/listings/{pincode}?city=bangalore&listing_type=sale",
            "buy_vs_rent": "/api/property/buy-vs-rent?property_price=5000000&monthly_rent=20000",
            "circle_rate": "/api/registry/circle-rate/{pincode}",
            "registry_transactions": "/api/registry/transactions/{pincode}",
            "area_activity": "/api/activity/score/{pincode}",
            "demand_analysis": "/api/activity/demand/{area}?city=bangalore",
            "emi_calculator": "/api/calculator/emi?loan_amount=5000000&interest_rate=8.5&tenure_years=20",
            "full_calculation": "/api/calculator/full-calculation?property_price=7500000",
            "bank_comparison": "/api/calculator/compare-banks?loan_amount=5000000",
        },
    }
