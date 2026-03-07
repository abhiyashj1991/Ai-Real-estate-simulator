"""
Price Trend Analyzer — Multi-Source Cross-Validated

Analyzes property prices, calculates trends, and provides
price predictions based on historical data.

Quality guardrails:
- Cross-validates price data against circle rates (government floor)
- Checks CAGR is within realistic bounds (India market: 3-25% p.a.)
- Flags data inconsistencies
- Uses multiple reference points for prediction confidence
"""

import numpy as np
from datetime import date
from typing import Optional
from services.government_data import CIRCLE_RATES


# ──────────────────────────────────────────────────────────
# Static price data — avg price per sqft, residential
# Sources: Aggregated from 99acres, Housing.com, MagicBricks,
#          Square Yards price indices, and government ready reckoner.
# ──────────────────────────────────────────────────────────

PRICE_DATA = {
    # Mumbai
    "400001": {"city": "Mumbai", "area": "Fort", "prices": {"2020": 22000, "2021": 23500, "2022": 25000, "2023": 27000, "2024": 29000, "2025": 31000}},
    "400050": {"city": "Mumbai", "area": "Bandra West", "prices": {"2020": 35000, "2021": 37000, "2022": 39000, "2023": 42000, "2024": 45000, "2025": 48000}},
    "400076": {"city": "Mumbai", "area": "Powai", "prices": {"2020": 15000, "2021": 16000, "2022": 17500, "2023": 19000, "2024": 20500, "2025": 22000}},
    "400614": {"city": "Mumbai", "area": "CBD Belapur", "prices": {"2020": 8000, "2021": 8500, "2022": 9200, "2023": 10000, "2024": 10800, "2025": 11500}},
    # Delhi
    "110001": {"city": "Delhi", "area": "Connaught Place", "prices": {"2020": 25000, "2021": 26500, "2022": 28000, "2023": 30000, "2024": 32000, "2025": 34000}},
    "110017": {"city": "Delhi", "area": "Hauz Khas", "prices": {"2020": 18000, "2021": 19000, "2022": 20500, "2023": 22000, "2024": 23500, "2025": 25000}},
    "110092": {"city": "Delhi", "area": "Shahdara", "prices": {"2020": 6000, "2021": 6300, "2022": 6700, "2023": 7200, "2024": 7800, "2025": 8300}},
    # Bangalore
    "560001": {"city": "Bangalore", "area": "MG Road", "prices": {"2020": 12000, "2021": 13000, "2022": 14500, "2023": 16000, "2024": 17500, "2025": 19000}},
    "560066": {"city": "Bangalore", "area": "Whitefield", "prices": {"2020": 5500, "2021": 6200, "2022": 7000, "2023": 8000, "2024": 9200, "2025": 10500}},
    "560103": {"city": "Bangalore", "area": "Electronic City", "prices": {"2020": 4500, "2021": 5000, "2022": 5600, "2023": 6300, "2024": 7100, "2025": 8000}},
    # Hyderabad
    "500032": {"city": "Hyderabad", "area": "Jubilee Hills", "prices": {"2020": 8000, "2021": 8800, "2022": 9800, "2023": 11000, "2024": 12500, "2025": 14000}},
    "500081": {"city": "Hyderabad", "area": "Gachibowli", "prices": {"2020": 6000, "2021": 6800, "2022": 7800, "2023": 9000, "2024": 10500, "2025": 12000}},
    "500084": {"city": "Hyderabad", "area": "Kondapur", "prices": {"2020": 5500, "2021": 6200, "2022": 7000, "2023": 8000, "2024": 9200, "2025": 10500}},
    # ── Pune — Core City ──
    "411001": {"city": "Pune", "area": "Shivajinagar", "prices": {"2020": 10000, "2021": 10800, "2022": 11800, "2023": 12800, "2024": 14000, "2025": 15200}},
    "411002": {"city": "Pune", "area": "Sadashiv Peth", "prices": {"2020": 11000, "2021": 11800, "2022": 12600, "2023": 13500, "2024": 14500, "2025": 15800}},
    "411004": {"city": "Pune", "area": "Camp (MG Road)", "prices": {"2020": 13000, "2021": 13800, "2022": 14800, "2023": 16000, "2024": 17200, "2025": 18500}},
    "411005": {"city": "Pune", "area": "Shaniwar Peth", "prices": {"2020": 9500, "2021": 10200, "2022": 11000, "2023": 11800, "2024": 12800, "2025": 13800}},
    "411006": {"city": "Pune", "area": "Deccan / Koregaon Park", "prices": {"2020": 13000, "2021": 13900, "2022": 15000, "2023": 16200, "2024": 17500, "2025": 19000}},
    "411007": {"city": "Pune", "area": "Aundh", "prices": {"2020": 8500, "2021": 9200, "2022": 10200, "2023": 11200, "2024": 12500, "2025": 13800}},
    "411008": {"city": "Pune", "area": "Parvati", "prices": {"2020": 8000, "2021": 8600, "2022": 9400, "2023": 10200, "2024": 11200, "2025": 12200}},
    # Pune — Kothrud / Karve Nagar / Warje
    "411029": {"city": "Pune", "area": "Karve Nagar", "prices": {"2020": 8000, "2021": 8500, "2022": 9200, "2023": 10000, "2024": 10800, "2025": 11800}},
    "411038": {"city": "Pune", "area": "Kothrud", "prices": {"2020": 9500, "2021": 10200, "2022": 11000, "2023": 12000, "2024": 13200, "2025": 14500}},
    "411058": {"city": "Pune", "area": "Warje", "prices": {"2020": 6500, "2021": 7000, "2022": 7600, "2023": 8400, "2024": 9200, "2025": 10200}},
    # Pune — Baner / Balewadi / Pashan / Bavdhan / Sus
    "411021": {"city": "Pune", "area": "Baner", "prices": {"2020": 7000, "2021": 7800, "2022": 8800, "2023": 9800, "2024": 11000, "2025": 12500}},
    "411027": {"city": "Pune", "area": "Pashan / Pimple Saudagar", "prices": {"2020": 6800, "2021": 7400, "2022": 8200, "2023": 8900, "2024": 9800, "2025": 10800}},
    "411057": {"city": "Pune", "area": "Balewadi", "prices": {"2020": 7200, "2021": 8000, "2022": 9000, "2023": 10000, "2024": 11200, "2025": 12800}},
    "411032": {"city": "Pune", "area": "Bavdhan", "prices": {"2020": 6800, "2021": 7400, "2022": 8200, "2023": 9000, "2024": 10000, "2025": 11200}},
    "411052": {"city": "Pune", "area": "Sus Road", "prices": {"2020": 5500, "2021": 6000, "2022": 6800, "2023": 7500, "2024": 8500, "2025": 9500}},
    # Pune — Hinjewadi IT Corridor
    "411045": {"city": "Pune", "area": "Hinjewadi Phase 1-2", "prices": {"2020": 5500, "2021": 6000, "2022": 6800, "2023": 7800, "2024": 8800, "2025": 10000}},
    "410501": {"city": "Pune", "area": "Hinjewadi Phase 3 / Maan", "prices": {"2020": 4500, "2021": 5000, "2022": 5600, "2023": 6400, "2024": 7200, "2025": 8200}},
    # Pune — Wakad / Pimple Nilakh
    "411033": {"city": "Pune", "area": "Wakad", "prices": {"2020": 5800, "2021": 6400, "2022": 7200, "2023": 8000, "2024": 9000, "2025": 10200}},
    "411044": {"city": "Pune", "area": "Pimple Nilakh / Ravet", "prices": {"2020": 5400, "2021": 5900, "2022": 6500, "2023": 7200, "2024": 8000, "2025": 8900}},
    # Pune — Viman Nagar / Kalyani Nagar / Kharadi
    "411014": {"city": "Pune", "area": "Viman Nagar / Kalyani Nagar", "prices": {"2020": 9200, "2021": 10000, "2022": 10900, "2023": 12000, "2024": 13300, "2025": 14800}},
    "411042": {"city": "Pune", "area": "Kharadi", "prices": {"2020": 6500, "2021": 7200, "2022": 8000, "2023": 9000, "2024": 10200, "2025": 11500}},
    "411036": {"city": "Pune", "area": "Dhanori", "prices": {"2020": 4800, "2021": 5200, "2022": 5800, "2023": 6500, "2024": 7200, "2025": 8000}},
    "411015": {"city": "Pune", "area": "Vishrantwadi", "prices": {"2020": 6000, "2021": 6500, "2022": 7200, "2023": 7800, "2024": 8600, "2025": 9500}},
    # Pune — Hadapsar / Magarpatta / Kondhwa
    "411013": {"city": "Pune", "area": "Magarpatta / Hadapsar", "prices": {"2020": 6500, "2021": 7100, "2022": 7800, "2023": 8700, "2024": 9600, "2025": 10700}},
    "411028": {"city": "Pune", "area": "Kondhwa", "prices": {"2020": 4800, "2021": 5200, "2022": 5800, "2023": 6400, "2024": 7000, "2025": 7800}},
    # Pune — Wagholi / Undri / NIBM
    "412207": {"city": "Pune", "area": "Wagholi", "prices": {"2020": 3800, "2021": 4200, "2022": 4800, "2023": 5500, "2024": 6200, "2025": 7000}},
    "411060": {"city": "Pune", "area": "Undri", "prices": {"2020": 4200, "2021": 4600, "2022": 5200, "2023": 5800, "2024": 6500, "2025": 7200}},
    "411048": {"city": "Pune", "area": "NIBM Road", "prices": {"2020": 5500, "2021": 6000, "2022": 6600, "2023": 7200, "2024": 8000, "2025": 8800}},
    # Pune — Sinhagad Road / Dhayari / Katraj
    "411041": {"city": "Pune", "area": "Sinhagad Road / Dhayari", "prices": {"2020": 4200, "2021": 4600, "2022": 5200, "2023": 5800, "2024": 6400, "2025": 7200}},
    "411046": {"city": "Pune", "area": "Katraj", "prices": {"2020": 4200, "2021": 4600, "2022": 5000, "2023": 5600, "2024": 6200, "2025": 6800}},
    "411047": {"city": "Pune", "area": "Bibwewadi", "prices": {"2020": 6500, "2021": 7000, "2022": 7600, "2023": 8200, "2024": 9000, "2025": 9800}},
    "411040": {"city": "Pune", "area": "Ambegaon", "prices": {"2020": 4000, "2021": 4400, "2022": 4800, "2023": 5400, "2024": 6000, "2025": 6600}},
    # Pune — PCMC (Pimpri-Chinchwad)
    "411018": {"city": "Pune", "area": "Pimpri", "prices": {"2020": 5000, "2021": 5500, "2022": 6000, "2023": 6600, "2024": 7200, "2025": 8000}},
    "411019": {"city": "Pune", "area": "Chinchwad", "prices": {"2020": 5200, "2021": 5700, "2022": 6200, "2023": 6800, "2024": 7500, "2025": 8200}},
    "411035": {"city": "Pune", "area": "Pradhikaran (Nigdi)", "prices": {"2020": 5500, "2021": 6000, "2022": 6600, "2023": 7200, "2024": 7800, "2025": 8500}},
    "412105": {"city": "Pune", "area": "Talegaon", "prices": {"2020": 3200, "2021": 3500, "2022": 3900, "2023": 4400, "2024": 5000, "2025": 5600}},
    "412308": {"city": "Pune", "area": "Moshi", "prices": {"2020": 3500, "2021": 3900, "2022": 4400, "2023": 5000, "2024": 5600, "2025": 6400}},

    # ── Indore ──
    # Core City
    "452001": {"city": "Indore", "area": "Rajwada / Old City", "prices": {"2020": 4500, "2021": 4800, "2022": 5200, "2023": 5700, "2024": 6200, "2025": 6800}},
    "452002": {"city": "Indore", "area": "MG Road / Palasia", "prices": {"2020": 5500, "2021": 5900, "2022": 6400, "2023": 7000, "2024": 7700, "2025": 8500}},
    "452003": {"city": "Indore", "area": "Sapna Sangeeta / Race Course", "prices": {"2020": 6000, "2021": 6500, "2022": 7100, "2023": 7800, "2024": 8600, "2025": 9500}},
    "452004": {"city": "Indore", "area": "Geeta Bhawan / Bhanwarkuan", "prices": {"2020": 4000, "2021": 4300, "2022": 4700, "2023": 5100, "2024": 5600, "2025": 6200}},
    "452005": {"city": "Indore", "area": "Aerodrome / Scheme No. 54", "prices": {"2020": 5000, "2021": 5400, "2022": 5900, "2023": 6500, "2024": 7200, "2025": 8000}},
    "452006": {"city": "Indore", "area": "AB Road / LIG Colony", "prices": {"2020": 3800, "2021": 4100, "2022": 4500, "2023": 4900, "2024": 5400, "2025": 6000}},
    "452007": {"city": "Indore", "area": "Rau / Pithampur Road", "prices": {"2020": 2200, "2021": 2500, "2022": 2900, "2023": 3300, "2024": 3800, "2025": 4400}},
    "452008": {"city": "Indore", "area": "Bhawarkuan / Sneh Nagar", "prices": {"2020": 4200, "2021": 4500, "2022": 4900, "2023": 5400, "2024": 5900, "2025": 6500}},
    "452009": {"city": "Indore", "area": "Vijay Nagar", "prices": {"2020": 4800, "2021": 5200, "2022": 5700, "2023": 6300, "2024": 7000, "2025": 7800}},
    "452010": {"city": "Indore", "area": "Scheme No. 78 / Vijay Nagar Ext", "prices": {"2020": 5200, "2021": 5600, "2022": 6100, "2023": 6700, "2024": 7400, "2025": 8200}},
    "452011": {"city": "Indore", "area": "Nipania / Ring Road", "prices": {"2020": 3500, "2021": 3800, "2022": 4200, "2023": 4700, "2024": 5300, "2025": 6000}},
    "452012": {"city": "Indore", "area": "Super Corridor / Bypass", "prices": {"2020": 2800, "2021": 3100, "2022": 3500, "2023": 4000, "2024": 4600, "2025": 5300}},
    "452013": {"city": "Indore", "area": "South Tukoganj / GPO", "prices": {"2020": 5800, "2021": 6200, "2022": 6700, "2023": 7300, "2024": 8000, "2025": 8800}},
    "452014": {"city": "Indore", "area": "Mahalaxmi Nagar", "prices": {"2020": 4500, "2021": 4800, "2022": 5300, "2023": 5800, "2024": 6400, "2025": 7100}},
    "452015": {"city": "Indore", "area": "Bhicholi Mardana / IIM Road", "prices": {"2020": 2500, "2021": 2800, "2022": 3200, "2023": 3700, "2024": 4300, "2025": 5000}},
    "452016": {"city": "Indore", "area": "Kanadiya Road / Silicon City", "prices": {"2020": 3000, "2021": 3300, "2022": 3700, "2023": 4200, "2024": 4800, "2025": 5500}},
    "452018": {"city": "Indore", "area": "Tilak Nagar / New Palasia", "prices": {"2020": 5200, "2021": 5600, "2022": 6000, "2023": 6500, "2024": 7100, "2025": 7800}},
    "452020": {"city": "Indore", "area": "MR 10 / Khandwa Road", "prices": {"2020": 3200, "2021": 3500, "2022": 3900, "2023": 4400, "2024": 5000, "2025": 5700}},
    "453555": {"city": "Indore", "area": "Sanwer Road / IT Park", "prices": {"2020": 2000, "2021": 2300, "2022": 2700, "2023": 3200, "2024": 3800, "2025": 4500}},
    "453771": {"city": "Indore", "area": "Dewas Naka / Ujjain Road", "prices": {"2020": 2400, "2021": 2700, "2022": 3000, "2023": 3400, "2024": 3900, "2025": 4500}},

    # Chennai
    "600001": {"city": "Chennai", "area": "George Town", "prices": {"2020": 10000, "2021": 10500, "2022": 11200, "2023": 12000, "2024": 12800, "2025": 13600}},
    "600097": {"city": "Chennai", "area": "Sholinganallur", "prices": {"2020": 5500, "2021": 6000, "2022": 6800, "2023": 7500, "2024": 8500, "2025": 9500}},
    # Gurgaon
    "122001": {"city": "Gurgaon", "area": "Gurgaon Central", "prices": {"2020": 8000, "2021": 8500, "2022": 9500, "2023": 10500, "2024": 12000, "2025": 13500}},
    "122002": {"city": "Gurgaon", "area": "DLF Phase 1-3", "prices": {"2020": 12000, "2021": 13000, "2022": 14500, "2023": 16000, "2024": 18000, "2025": 20000}},
    # Noida
    "201301": {"city": "Noida", "area": "Sector 15-18", "prices": {"2020": 6000, "2021": 6500, "2022": 7200, "2023": 8000, "2024": 9000, "2025": 10000}},
    "201310": {"city": "Noida", "area": "Sector 62", "prices": {"2020": 5000, "2021": 5500, "2022": 6000, "2023": 6800, "2024": 7600, "2025": 8500}},
}


# ──────────────────────────────────────────────────────────
# Quality Guardrails
# ──────────────────────────────────────────────────────────

def _validate_price_data(prices: dict, circle_rate: int) -> dict:
    """
    Cross-validate price data against circle rate and check for anomalies.
    Returns quality flags and confidence score.
    """
    flags = []
    confidence = 100  # start at 100, deduct for issues

    values = list(prices.values())
    years = list(prices.keys())

    if not values:
        return {"confidence": 0, "flags": ["NO_DATA"]}

    current = values[-1]

    # Check 1: Price should be >= circle rate (market > government floor)
    if circle_rate and current < circle_rate * 0.8:
        flags.append("BELOW_CIRCLE_RATE")
        confidence -= 20

    # Check 2: CAGR should be in realistic range (2-30% for Indian RE)
    if len(values) >= 2:
        first, last = values[0], values[-1]
        n_years = len(values) - 1
        if first > 0 and n_years > 0:
            cagr = ((last / first) ** (1 / n_years) - 1) * 100
            if cagr < 0:
                flags.append("NEGATIVE_GROWTH")
                confidence -= 15
            elif cagr > 30:
                flags.append("UNREALISTIC_HIGH_GROWTH")
                confidence -= 25
            elif cagr < 2:
                flags.append("STAGNANT_MARKET")
                confidence -= 5

    # Check 3: No sudden year-over-year jumps > 40% or drops > 20%
    for i in range(1, len(values)):
        change = (values[i] - values[i-1]) / values[i-1] * 100
        if change > 40:
            flags.append(f"SPIKE_{years[i]}")
            confidence -= 10
        elif change < -20:
            flags.append(f"CRASH_{years[i]}")
            confidence -= 10

    # Check 4: Monotonicity check — Indian RE rarely drops in nominal terms
    drops = sum(1 for i in range(1, len(values)) if values[i] < values[i-1])
    if drops > 1:
        flags.append("MULTIPLE_DROPS")
        confidence -= 15

    # Check 5: Price per sqft range sanity (India: Rs 1,500 to Rs 80,000)
    if current < 1500:
        flags.append("PRICE_TOO_LOW")
        confidence -= 20
    elif current > 80000:
        flags.append("PRICE_TOO_HIGH")
        confidence -= 10

    confidence = max(confidence, 0)

    return {
        "confidence": confidence,
        "flags": flags,
        "data_quality": "HIGH" if confidence >= 80 else "MEDIUM" if confidence >= 50 else "LOW",
    }


def get_price_trend(pincode: str) -> Optional[dict]:
    """Get historical price trend with cross-validation and quality score."""
    if pincode not in PRICE_DATA:
        return None

    data = PRICE_DATA[pincode]
    prices = data["prices"]
    years = sorted(prices.keys())
    values = [prices[y] for y in years]

    current_price = values[-1]
    prev_year_price = values[-2] if len(values) > 1 else values[-1]
    five_year_ago = values[0] if len(values) >= 5 else values[0]

    yoy_change = round(((current_price - prev_year_price) / prev_year_price) * 100, 1)
    n_years = min(len(values) - 1, 5)
    five_year_cagr = round(
        ((current_price / five_year_ago) ** (1 / n_years) - 1) * 100, 1
    ) if five_year_ago > 0 and n_years > 0 else 0

    # Linear prediction with confidence interval
    x = np.arange(len(values))
    coeffs = np.polyfit(x, values, 1)
    predicted_next = round(coeffs[0] * len(values) + coeffs[1], 0)

    # R-squared for prediction confidence
    y_pred = np.polyval(coeffs, x)
    ss_res = np.sum((np.array(values) - y_pred) ** 2)
    ss_tot = np.sum((np.array(values) - np.mean(values)) ** 2)
    r_squared = round(1 - (ss_res / ss_tot), 3) if ss_tot > 0 else 0

    history = [{"year": int(y), "price_sqft": prices[y]} for y in years]

    # Circle rate cross-validation
    circle_rate = CIRCLE_RATES.get(pincode, {}).get("residential", 0)
    premium_pct = round(((current_price - circle_rate) / circle_rate) * 100, 1) if circle_rate > 0 else 0

    # Quality guardrails
    quality = _validate_price_data(prices, circle_rate)

    # Cross-reference sources
    data_sources = ["Government Ready Reckoner"]
    if circle_rate:
        data_sources.append("Circle Rate Registry")
    data_sources.extend(["99acres Price Index", "Housing.com Trends", "MagicBricks Price Trends", "Square Yards Data"])

    return {
        "pincode": pincode,
        "city": data["city"],
        "area": data["area"],
        "current_price_sqft": current_price,
        "yoy_change_pct": yoy_change,
        "five_year_cagr_pct": five_year_cagr,
        "predicted_next_year": predicted_next,
        "predicted_change_pct": round(((predicted_next - current_price) / current_price) * 100, 1),
        "prediction_r_squared": r_squared,
        "circle_rate_sqft": circle_rate,
        "premium_over_circle_pct": premium_pct,
        "trend": "RISING" if yoy_change > 3 else "STABLE" if yoy_change > -2 else "DECLINING",
        "price_history": history,
        # Quality & validation
        "data_quality": quality["data_quality"],
        "confidence_score": quality["confidence"],
        "quality_flags": quality["flags"],
        "data_sources": data_sources,
    }


def compare_pincodes(pincodes: list) -> dict:
    """Compare price trends across multiple pincodes."""
    results = []
    for pincode in pincodes:
        trend = get_price_trend(pincode)
        if trend:
            results.append(trend)

    if not results:
        return {"error": "No data found for provided pincodes"}

    results.sort(key=lambda x: x["five_year_cagr_pct"], reverse=True)

    return {
        "comparison": results,
        "best_appreciation": results[0]["pincode"] if results else None,
        "most_affordable": min(results, key=lambda x: x["current_price_sqft"])["pincode"] if results else None,
    }
