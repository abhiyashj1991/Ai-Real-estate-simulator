# AI Real Estate Simulator - India Market
## Product & Technical Plan

---

## 1. Product Vision

A web-based simulator that helps end customers understand real estate dynamics at a **micro-area level (pincode)** in India — covering pricing, trends, footfall activity, property availability, buy vs rent analysis, registry data, and loan calculations.

---

## 2. Core Modules

### Module 1: Micro-Area Price Intelligence (Pincode-based)
**What it does:** User enters a pincode and gets current price per sq.ft for that micro-area.

- Average property price (per sq.ft) for the pincode
- Price segmentation: residential vs commercial
- Price comparison with neighboring pincodes
- Historical price data (last 1, 3, 5 years)

**Data Sources:**
- MagicBricks / 99acres / Housing.com (scraping or API)
- Government circle rates (state-wise stamp duty portals)
- NHB RESIDEX (National Housing Bank index)

---

### Module 2: Micro-Area Trend Analysis
**What it does:** Shows price trends, growth rate, and demand indicators for a pincode.

- YoY price appreciation/depreciation %
- Supply trend (new projects launched)
- Demand trend (search volume, inquiry data)
- Infrastructure development signals (metro, highway, IT park announcements)

**Data Sources:**
- Google Trends API (search interest for area)
- News APIs for infrastructure announcements
- Historical price data from Module 1

---

### Module 3: Footfall & Activity Index (Secondary Data Proxy)
**What it does:** Estimates area "livability" and commercial activity using secondary data proxies.

| Proxy Signal             | What it Indicates                    | Source                          |
|--------------------------|--------------------------------------|---------------------------------|
| Swiggy/Zomato orders     | Food delivery demand, population density | Swiggy/Zomato (if API available), or proxy via restaurant count |
| Restaurant/shop density  | Commercial activity                  | Google Maps Places API          |
| ATM/Bank branch density  | Financial activity                   | RBI data / Google Maps          |
| School/Hospital count    | Family-friendliness                  | Google Maps Places API          |
| Public transport stops   | Connectivity                         | Google Maps / OpenStreetMap     |

- Generate a composite **"Area Activity Score"** (0-100)
- Compare across pincodes

**Data Sources:**
- Google Maps Places API (nearby search by category)
- OpenStreetMap / Overpass API
- Swiggy/Zomato restaurant count as proxy (web scraping)

---

### Module 4: Property Listings & Buy vs Rent Analysis
**What it does:** Shows available properties in the pincode and calculates whether buying or renting is more economical.

**Property Listings:**
- Fetch available properties (sale + rent) for the pincode
- Show: price, size (sq.ft), type (1BHK/2BHK/villa), builder, age

**Buy vs Rent Calculator:**
- Inputs: property price, monthly rent, expected appreciation %, investment return %, time horizon
- Output: Break-even year, total cost of ownership vs renting
- Visual chart showing crossover point

**Data Sources:**
- 99acres / MagicBricks / Housing.com APIs or scraping
- User inputs for calculator

---

### Module 5: Registry Data — Units Sold
**What it does:** Shows actual property transactions (units sold) from government registry data.

- Number of units registered per month/quarter
- Average transaction price from registry
- Trend: rising or falling transaction volumes
- Property type breakdown (flat, plot, commercial)

**Data Sources:**
- State government registry portals (IGR Maharashtra, RERA portals)
- Bricks Data / PropEquity (if budget allows)
- RERA registered project data (publicly available)

---

### Module 6: Loan EMI Calculator
**What it does:** Helps users calculate EMI, total interest, and affordability.

**Inputs:**
- Property price
- Down payment % (default: 20%)
- Loan amount (auto-calculated)
- Interest rate % (default: 8.5%)
- Loan tenure (years)

**Outputs:**
- Monthly EMI
- Total interest paid over tenure
- Total amount paid (principal + interest)
- Amortization schedule (year-wise breakdown)
- Income required (assumes EMI = 40% of income)

**Comparison Feature:**
- Compare EMI across 3-4 banks (SBI, HDFC, ICICI, Axis) with current rates

---

## 3. Tech Architecture

```
Frontend (React/Next.js)
    |
    v
Backend API (Python FastAPI)
    |
    ├── Data Aggregation Layer
    │     ├── Google Maps Places API
    │     ├── Web Scrapers (Swiggy, 99acres, MagicBricks)
    │     ├── Government Data Parsers (RERA, IGR, NHB)
    │     └── Google Trends API
    |
    ├── AI/ML Layer
    │     ├── Price Prediction Model (Linear Reg / XGBoost)
    │     ├── Area Score Calculator
    │     └── Trend Analysis Engine
    |
    ├── Calculator Engine
    │     ├── Buy vs Rent Analyzer
    │     └── Loan EMI Calculator
    |
    └── Database (PostgreSQL)
          ├── pincode_master
          ├── price_history
          ├── property_listings
          ├── registry_transactions
          └── area_activity_scores
```

---

## 4. Database Schema (Key Tables)

| Table                  | Key Columns                                                    |
|------------------------|----------------------------------------------------------------|
| pincode_master         | pincode, city, state, lat, lng, zone                           |
| price_history          | pincode, date, avg_price_sqft, property_type, source           |
| property_listings      | pincode, title, price, size_sqft, type, bedrooms, sale_or_rent |
| registry_transactions  | pincode, date, units_sold, avg_transaction_price, property_type|
| area_activity_scores   | pincode, restaurant_count, atm_count, school_count, score      |
| loan_rates             | bank_name, interest_rate, max_tenure, processing_fee           |

---

## 5. Implementation Phases

### Phase 1 — Foundation (Week 1-2)
- [ ] Project setup: Next.js frontend + FastAPI backend
- [ ] Pincode master database (India Post data — 19,000+ pincodes)
- [ ] Loan EMI Calculator (fully client-side, no external data needed)
- [ ] Buy vs Rent Calculator (client-side)
- [ ] Basic UI: pincode search, dashboard layout

### Phase 2 — Data Layer (Week 3-4)
- [ ] Google Maps Places API integration (area activity scoring)
- [ ] Property listings aggregation (scraping or API)
- [ ] Circle rate data ingestion (government sources)
- [ ] Area Activity Score algorithm

### Phase 3 — Intelligence (Week 5-6)
- [ ] Price trend analysis and visualization
- [ ] Registry data parser (start with Maharashtra IGR)
- [ ] Google Trends integration for demand signals
- [ ] Neighborhood comparison feature

### Phase 4 — AI & Polish (Week 7-8)
- [ ] Price prediction model (train on historical data)
- [ ] AI-generated area summary (using LLM)
- [ ] Mobile responsive design
- [ ] Performance optimization and caching

---

## 6. MVP Scope (What to build first)

For the quickest usable product, build these first:
1. **Pincode search + dashboard UI**
2. **Loan EMI Calculator** (zero external dependency)
3. **Buy vs Rent Calculator** (zero external dependency)
4. **Area Activity Score** (Google Maps API — single API key needed)
5. **Static price data** for top 50 cities (seed from public sources)

This gives a working product in ~2 weeks that users can interact with.

---

## 7. Key API Keys Needed

| Service              | Purpose                        | Cost        |
|----------------------|--------------------------------|-------------|
| Google Maps Platform | Places API, Geocoding          | Pay per use |
| Google Trends        | Search interest data           | Free        |
| India Post API       | Pincode validation             | Free        |
| News API             | Infrastructure announcements   | Free tier   |

---

## 8. File Structure (Proposed)

```
ai-real-estate-simulator/
├── frontend/                    # Next.js app
│   ├── app/
│   │   ├── page.tsx             # Home — pincode search
│   │   ├── dashboard/
│   │   │   └── [pincode]/
│   │   │       └── page.tsx     # Main dashboard for a pincode
│   │   ├── calculator/
│   │   │   ├── emi/page.tsx     # EMI calculator
│   │   │   └── buy-vs-rent/page.tsx
│   │   └── compare/page.tsx     # Compare pincodes
│   ├── components/
│   │   ├── PincodeSearch.tsx
│   │   ├── PriceChart.tsx
│   │   ├── ActivityScore.tsx
│   │   ├── PropertyList.tsx
│   │   ├── EMICalculator.tsx
│   │   ├── BuyVsRentChart.tsx
│   │   └── RegistryStats.tsx
│   └── lib/
│       └── api.ts               # API client
│
├── backend/                     # FastAPI
│   ├── main.py                  # App entry
│   ├── routers/
│   │   ├── pincode.py           # Pincode lookup & area info
│   │   ├── price.py             # Price data & trends
│   │   ├── property.py          # Listings
│   │   ├── registry.py          # Registry transaction data
│   │   ├── activity.py          # Area activity score
│   │   └── calculator.py        # EMI & buy vs rent
│   ├── services/
│   │   ├── google_maps.py
│   │   ├── scraper.py
│   │   ├── trend_analyzer.py
│   │   └── price_predictor.py
│   ├── models/
│   │   └── schemas.py
│   └── db/
│       ├── database.py
│       └── seed_data/
│           └── pincodes.csv
│
├── data/                        # Static datasets
│   ├── circle_rates.csv
│   ├── bank_loan_rates.csv
│   └── top_cities_prices.csv
│
├── PLAN.md
└── README.md
```

---

## 9. User Flow

```
[User opens app]
       |
       v
[Enter Pincode] ──> [Dashboard]
                        |
        ┌───────────────┼───────────────────┐
        |               |                   |
   [Price Info]    [Area Score]     [Properties]
   - Current rate  - Activity idx  - For sale
   - Trend chart   - Amenities     - For rent
   - Prediction    - Footfall      - Buy vs Rent
        |               |                   |
        └───────────────┼───────────────────┘
                        |
              [Registry Data]        [Loan Calculator]
              - Units sold           - EMI
              - Transaction trend    - Amortization
              - Avg price            - Bank comparison
```
