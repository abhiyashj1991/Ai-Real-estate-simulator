"""
Property Listings Scraper — Multi-Source

Scrapes property listings from:
1. 99acres
2. MagicBricks
3. Housing.com
4. NoBroker
5. Square Yards

Uses BeautifulSoup for HTML parsing with httpx for async requests.
All requests go through proxy_manager for rotation/ScraperAPI.
"""

import re
import httpx
from bs4 import BeautifulSoup
from datetime import date
from typing import Optional
from services.proxy_manager import make_request


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}


# ──────────────────────────────────────────────────────────
# Parsers
# ──────────────────────────────────────────────────────────

def _parse_price(price_str: str) -> Optional[float]:
    """Parse price strings like '45 Lac', '1.2 Cr', '25,000/month'."""
    if not price_str:
        return None
    price_str = price_str.strip().lower().replace(",", "").replace("₹", "").replace("\u20b9", "")

    cr_match = re.search(r"([\d.]+)\s*cr", price_str)
    if cr_match:
        return float(cr_match.group(1)) * 10_000_000

    lac_match = re.search(r"([\d.]+)\s*(?:lac|lakh|l\b)", price_str)
    if lac_match:
        return float(lac_match.group(1)) * 100_000

    k_match = re.search(r"([\d.]+)\s*(?:k|thousand)", price_str)
    if k_match:
        return float(k_match.group(1)) * 1000

    num_match = re.search(r"([\d.]+)", price_str)
    if num_match:
        val = float(num_match.group(1))
        if val > 1000:  # likely raw number
            return val

    return None


def _parse_sqft(size_str: str) -> Optional[float]:
    """Parse size strings like '1200 sq.ft', '1,500 sqft', '111.48 sq.m.'."""
    if not size_str:
        return None
    size_str = size_str.replace(",", "")
    # Try sq.ft first
    match = re.search(r"([\d.]+)\s*(?:sq\.?\s*ft|sqft)", size_str, re.IGNORECASE)
    if match:
        return float(match.group(1))
    # Try sq.m (convert to sqft)
    match_m = re.search(r"([\d.]+)\s*(?:sq\.?\s*m|sqm)", size_str, re.IGNORECASE)
    if match_m:
        return round(float(match_m.group(1)) * 10.7639, 1)
    return None


def _detect_bhk(text: str) -> Optional[int]:
    """Detect BHK count from title/description."""
    if not text:
        return None
    match = re.search(r"(\d+)\s*bhk", text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    match = re.search(r"(\d+)\s*rk", text, re.IGNORECASE)
    if match:
        return 1  # 1 RK = studio
    return None


def _detect_property_type(text: str) -> str:
    """Detect property type from title/description."""
    if not text:
        return "apartment"
    text_lower = text.lower()
    if "villa" in text_lower or "bungalow" in text_lower or "row house" in text_lower:
        return "villa"
    elif "plot" in text_lower or "land" in text_lower:
        return "plot"
    elif any(w in text_lower for w in ["commercial", "office", "shop", "showroom", "warehouse"]):
        return "commercial"
    elif "penthouse" in text_lower:
        return "penthouse"
    elif "studio" in text_lower or "1 rk" in text_lower:
        return "studio"
    elif "duplex" in text_lower:
        return "duplex"
    return "apartment"


def _detect_furnishing(text: str) -> Optional[str]:
    """Detect furnishing status."""
    if not text:
        return None
    text_lower = text.lower()
    if "fully furnished" in text_lower or "fully-furnished" in text_lower:
        return "fully_furnished"
    elif "semi furnished" in text_lower or "semi-furnished" in text_lower:
        return "semi_furnished"
    elif "unfurnished" in text_lower:
        return "unfurnished"
    return None


def _detect_floor(text: str) -> Optional[str]:
    """Detect floor info."""
    if not text:
        return None
    match = re.search(r"(\d+)\s*(?:th|st|nd|rd)?\s*(?:floor|flr)", text, re.IGNORECASE)
    if match:
        return match.group(0).strip()
    if "ground floor" in text.lower():
        return "Ground Floor"
    return None


def _detect_bathrooms(text: str) -> Optional[int]:
    """Detect bathroom count."""
    if not text:
        return None
    match = re.search(r"(\d+)\s*(?:bath|bathroom|toilet)", text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return None


def _build_listing(
    title: str,
    price: Optional[float],
    size: Optional[float],
    address: str,
    source: str,
    source_url: str,
    pincode: str,
    listing_type: str,
    extra_text: str = "",
) -> dict:
    """Build a standardized listing dict with all enriched fields."""
    combined_text = f"{title} {extra_text}"
    price_per_sqft = None
    if price and size and size > 0:
        price_per_sqft = round(price / size, 2)

    return {
        "title": title,
        "price": price,
        "size_sqft": size,
        "price_per_sqft": price_per_sqft,
        "property_type": _detect_property_type(combined_text),
        "bedrooms": _detect_bhk(combined_text),
        "bathrooms": _detect_bathrooms(combined_text),
        "furnishing": _detect_furnishing(combined_text),
        "floor_info": _detect_floor(combined_text),
        "listing_type": listing_type,
        "address": address,
        "source": source,
        "source_url": source_url,
        "pincode": pincode,
        "listed_date": str(date.today()),
    }


# ──────────────────────────────────────────────────────────
# Quality Guardrails
# ──────────────────────────────────────────────────────────

def _validate_listing(listing: dict) -> bool:
    """Validate listing data quality. Reject clearly bad data."""
    # Must have title
    if not listing.get("title"):
        return False

    price = listing.get("price")
    size = listing.get("size_sqft")
    ppsqft = listing.get("price_per_sqft")

    # Price sanity: residential property in India typically Rs 5L to Rs 50Cr
    if price is not None:
        if price < 100_000 or price > 500_000_000:
            return False

    # Size sanity: 100 sqft to 50,000 sqft
    if size is not None:
        if size < 100 or size > 50_000:
            return False

    # Price per sqft sanity: Rs 1,000 to Rs 1,00,000
    if ppsqft is not None:
        if ppsqft < 1000 or ppsqft > 100_000:
            return False

    return True


def _deduplicate_listings(listings: list) -> list:
    """Remove duplicate listings based on title similarity and price."""
    seen = set()
    unique = []
    for l in listings:
        # Create a fingerprint from normalized title + price
        title_norm = re.sub(r'\s+', ' ', (l.get("title") or "").lower().strip())[:60]
        price_bucket = int((l.get("price") or 0) / 100_000)  # bucket by lakh
        key = f"{title_norm}_{price_bucket}"
        if key not in seen:
            seen.add(key)
            unique.append(l)
    return unique


# ──────────────────────────────────────────────────────────
# Source 1: 99acres
# ──────────────────────────────────────────────────────────

async def scrape_99acres(city: str, pincode: str, listing_type: str = "sale", page: int = 1) -> list:
    """Scrape property listings from 99acres — pincode-specific search."""
    city_slug = city.lower().replace(" ", "-")
    # Use pincode in search to get area-specific results
    if listing_type == "rent":
        url = f"https://www.99acres.com/search/property/rent/{city_slug}?search_type=QS&search_location=CP&pincode={pincode}&page={page}"
    else:
        url = f"https://www.99acres.com/search/property/buy/{city_slug}?search_type=QS&search_location=CP&pincode={pincode}&page={page}"

    listings = []
    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return listings

        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("[class*='tupleNew'], [class*='srpTuple']")

        for card in cards:
            try:
                title_el = card.select_one("[class*='tupleNew__tupleName'], h2, .body_med a")
                price_el = card.select_one("[class*='tupleNew__priceValWrap'], [class*='srpTuple__price']")
                size_el = card.select_one("[class*='tupleNew__area'], [class*='srpTuple__areaVal']")
                location_el = card.select_one("[class*='tupleNew__loc'], [class*='srpTuple__loc']")
                link_el = card.select_one("a[href]")
                desc_el = card.select_one("[class*='tupleNew__desc'], [class*='srpTuple__desc']")

                title = title_el.get_text(strip=True) if title_el else ""
                price = _parse_price(price_el.get_text(strip=True) if price_el else "")
                size = _parse_sqft(size_el.get_text(strip=True) if size_el else "")
                address = location_el.get_text(strip=True) if location_el else ""
                desc = desc_el.get_text(strip=True) if desc_el else ""
                source_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    source_url = href if href.startswith("http") else f"https://www.99acres.com{href}"

                if title:
                    listing = _build_listing(title, price, size, address, "99acres", source_url, pincode, listing_type, desc)
                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except (httpx.HTTPError, Exception):
        pass

    return listings


# ──────────────────────────────────────────────────────────
# Source 2: MagicBricks
# ──────────────────────────────────────────────────────────

async def scrape_magicbricks(city: str, pincode: str, listing_type: str = "sale", page: int = 1) -> list:
    """Scrape property listings from MagicBricks — pincode-specific search."""
    city_slug = city.lower().replace(" ", "-")
    # Use pincode parameter to filter by area
    if listing_type == "rent":
        url = f"https://www.magicbricks.com/property-for-rent/residential-real-estate?bedroom=&proptype=Multistorey-Apartment,Builder-Floor-Apartment,Penthouse,Studio-Apartment&cityName={city_slug}&pincode={pincode}"
    else:
        url = f"https://www.magicbricks.com/property-for-sale/residential-real-estate?bedroom=&proptype=Multistorey-Apartment,Builder-Floor-Apartment,Penthouse,Studio-Apartment&cityName={city_slug}&pincode={pincode}"

    listings = []
    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return listings

        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("[class*='mb-srp__card'], .mb-srp__list .mb-srp__card")

        for card in cards:
            try:
                title_el = card.select_one("[class*='mb-srp__card--title'], h2")
                price_el = card.select_one("[class*='mb-srp__card__price--amount']")
                size_el = card.select_one("[class*='mb-srp__card__summary--value']")
                link_el = card.select_one("a[href]")
                desc_el = card.select_one("[class*='mb-srp__card__summary']")

                title = title_el.get_text(strip=True) if title_el else ""
                price = _parse_price(price_el.get_text(strip=True) if price_el else "")
                size = _parse_sqft(size_el.get_text(strip=True) if size_el else "")
                desc = desc_el.get_text(strip=True) if desc_el else ""

                source_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    source_url = href if href.startswith("http") else f"https://www.magicbricks.com{href}"

                if title:
                    listing = _build_listing(title, price, size, "", "magicbricks", source_url, pincode, listing_type, desc)
                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except httpx.HTTPError:
        pass

    return listings


# ──────────────────────────────────────────────────────────
# Source 3: Housing.com
# ──────────────────────────────────────────────────────────

async def scrape_housing(city: str, pincode: str, listing_type: str = "sale", page: int = 1) -> list:
    """Scrape property listings from Housing.com."""
    city_slug = city.lower().replace(" ", "-")
    if listing_type == "rent":
        url = f"https://housing.com/in/rent/{city_slug}/{pincode}"
    else:
        url = f"https://housing.com/in/buy/{city_slug}/{pincode}"

    listings = []
    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return listings

        soup = BeautifulSoup(resp.text, "lxml")
        # Housing.com uses React — look for JSON-LD structured data first
        json_ld_scripts = soup.select('script[type="application/ld+json"]')
        for script in json_ld_scripts:
            try:
                import json
                data = json.loads(script.string)
                if isinstance(data, list):
                    for item in data:
                        if item.get("@type") in ("Product", "Offer", "RealEstateListing"):
                            title = item.get("name", "")
                            price = _parse_price(str(item.get("offers", {}).get("price", "")))
                            address = item.get("address", {}).get("streetAddress", "") if isinstance(item.get("address"), dict) else ""
                            if title:
                                listing = _build_listing(title, price, None, address, "housing.com", url, pincode, listing_type)
                                if _validate_listing(listing):
                                    listings.append(listing)
            except (ValueError, KeyError):
                continue

        # Fallback: parse HTML cards
        cards = soup.select("[class*='listing-card'], [class*='css-'], [data-q='search-card']")
        for card in cards:
            try:
                title_el = card.select_one("h2, h3, [class*='title'], [class*='name']")
                price_el = card.select_one("[class*='price']")
                size_el = card.select_one("[class*='area'], [class*='size'], [class*='super-area']")
                link_el = card.select_one("a[href]")
                desc_el = card.select_one("[class*='config'], [class*='detail']")

                title = title_el.get_text(strip=True) if title_el else ""
                price = _parse_price(price_el.get_text(strip=True) if price_el else "")
                size = _parse_sqft(size_el.get_text(strip=True) if size_el else "")
                desc = desc_el.get_text(strip=True) if desc_el else ""
                source_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    source_url = href if href.startswith("http") else f"https://housing.com{href}"

                if title:
                    listing = _build_listing(title, price, size, "", "housing.com", source_url, pincode, listing_type, desc)
                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except (httpx.HTTPError, Exception):
        pass

    return listings


# ──────────────────────────────────────────────────────────
# Source 4: NoBroker
# ──────────────────────────────────────────────────────────

async def scrape_nobroker(city: str, pincode: str, listing_type: str = "sale") -> list:
    """Scrape property listings from NoBroker API."""
    city_slug = city.lower().replace(" ", "-")

    # NoBroker has a semi-public JSON API
    if listing_type == "rent":
        url = f"https://www.nobroker.in/api/v3/multi/property/filter/region?searchParam={pincode}&city={city_slug}&type=rent&limit=20"
    else:
        url = f"https://www.nobroker.in/api/v3/multi/property/filter/region?searchParam={pincode}&city={city_slug}&type=sale&limit=20"

    listings = []
    try:
        resp = await make_request(url, headers={
            **HEADERS,
            "Referer": "https://www.nobroker.in/",
        }, use_scraper_api=False)

        if not resp or resp.status_code != 200:
            # Fallback to HTML scraping
            return await _scrape_nobroker_html(city, pincode, listing_type)

        data = resp.json()
        props = data.get("data", [])

        for prop in props:
            try:
                title = prop.get("title", "")
                price = prop.get("rent") if listing_type == "rent" else prop.get("price")
                if isinstance(price, str):
                    price = _parse_price(price)
                size = prop.get("carpetArea") or prop.get("builtUpArea")
                if isinstance(size, str):
                    size = _parse_sqft(size)
                address = prop.get("buildingName", "") + " " + prop.get("locality", "")
                prop_id = prop.get("id", "")
                source_url = f"https://www.nobroker.in/property/{listing_type}/{city_slug}/{prop_id}" if prop_id else ""

                bhk = prop.get("type", "")  # "2 BHK" etc
                furnishing = prop.get("furnishing", "")
                floor = prop.get("floor", "")
                bathrooms = prop.get("bathroom")

                if title or bhk:
                    full_title = f"{bhk} {title}".strip() if bhk else title
                    listing = _build_listing(
                        full_title, price, size, address.strip(),
                        "nobroker", source_url, pincode, listing_type,
                        f"{furnishing} {floor}"
                    )
                    # Override with structured data if available
                    if bathrooms:
                        try:
                            listing["bathrooms"] = int(bathrooms)
                        except (ValueError, TypeError):
                            pass
                    if furnishing:
                        furn_lower = furnishing.lower()
                        if "full" in furn_lower:
                            listing["furnishing"] = "fully_furnished"
                        elif "semi" in furn_lower:
                            listing["furnishing"] = "semi_furnished"
                        elif "unfurnished" in furn_lower or "un-furnished" in furn_lower:
                            listing["furnishing"] = "unfurnished"

                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except (httpx.HTTPError, Exception):
        pass

    return listings


async def _scrape_nobroker_html(city: str, pincode: str, listing_type: str) -> list:
    """Fallback HTML scraping for NoBroker."""
    city_slug = city.lower().replace(" ", "-")
    if listing_type == "rent":
        url = f"https://www.nobroker.in/property/rent/{city_slug}?searchParam={pincode}"
    else:
        url = f"https://www.nobroker.in/property/sale/{city_slug}?searchParam={pincode}"

    listings = []
    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return listings

        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("[class*='card'], [class*='property-card'], article")

        for card in cards:
            try:
                title_el = card.select_one("h2, h3, [class*='title'], [class*='heading']")
                price_el = card.select_one("[class*='price'], [class*='rent']")
                size_el = card.select_one("[class*='area'], [class*='size']")
                link_el = card.select_one("a[href]")
                desc_el = card.select_one("[class*='detail'], [class*='desc']")

                title = title_el.get_text(strip=True) if title_el else ""
                price = _parse_price(price_el.get_text(strip=True) if price_el else "")
                size = _parse_sqft(size_el.get_text(strip=True) if size_el else "")
                desc = desc_el.get_text(strip=True) if desc_el else ""
                source_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    source_url = href if href.startswith("http") else f"https://www.nobroker.in{href}"

                if title:
                    listing = _build_listing(title, price, size, "", "nobroker", source_url, pincode, listing_type, desc)
                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except (httpx.HTTPError, Exception):
        pass

    return listings


# ──────────────────────────────────────────────────────────
# Source 5: Square Yards
# ──────────────────────────────────────────────────────────

async def scrape_squareyards(city: str, pincode: str, listing_type: str = "sale") -> list:
    """Scrape property listings from Square Yards."""
    city_slug = city.lower().replace(" ", "-")
    if listing_type == "rent":
        url = f"https://www.squareyards.com/rent/property-for-rent-in-{city_slug}?pincode={pincode}"
    else:
        url = f"https://www.squareyards.com/sale/property-for-sale-in-{city_slug}?pincode={pincode}"

    listings = []
    try:
        resp = await make_request(url, headers=HEADERS, use_scraper_api=True)
        if not resp or resp.status_code != 200:
            return listings

        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("[class*='project-card'], [class*='property-card'], [class*='listing']")

        for card in cards:
            try:
                title_el = card.select_one("h2, h3, [class*='name'], [class*='title']")
                price_el = card.select_one("[class*='price']")
                size_el = card.select_one("[class*='area'], [class*='size'], [class*='sqft']")
                location_el = card.select_one("[class*='location'], [class*='address']")
                link_el = card.select_one("a[href]")
                desc_el = card.select_one("[class*='config'], [class*='detail']")

                title = title_el.get_text(strip=True) if title_el else ""
                price = _parse_price(price_el.get_text(strip=True) if price_el else "")
                size = _parse_sqft(size_el.get_text(strip=True) if size_el else "")
                address = location_el.get_text(strip=True) if location_el else ""
                desc = desc_el.get_text(strip=True) if desc_el else ""
                source_url = ""
                if link_el and link_el.get("href"):
                    href = link_el["href"]
                    source_url = href if href.startswith("http") else f"https://www.squareyards.com{href}"

                if title:
                    listing = _build_listing(title, price, size, address, "squareyards", source_url, pincode, listing_type, desc)
                    if _validate_listing(listing):
                        listings.append(listing)
            except Exception:
                continue

    except (httpx.HTTPError, Exception):
        pass

    return listings


# ──────────────────────────────────────────────────────────
# Aggregator with quality checks
# ──────────────────────────────────────────────────────────

def _get_area_keywords(pincode: str) -> list:
    """Get area name keywords for a pincode to filter scraped listings."""
    from services.price_analyzer import PRICE_DATA
    data = PRICE_DATA.get(pincode)
    if not data:
        return []
    area = data.get("area", "")
    # Split area name into searchable keywords (e.g. "Baner" from "Baner")
    # Remove common separators and short words
    keywords = []
    for part in re.split(r'[/,\-()]', area):
        part = part.strip()
        if len(part) >= 3:
            keywords.append(part.lower())
    return keywords


def _listing_matches_area(listing: dict, area_keywords: list, pincode: str) -> bool:
    """Check if a listing matches the target pincode area."""
    if not area_keywords:
        return True  # No area data — keep all

    # Check title, address, and source_url for area keywords
    searchable = " ".join([
        (listing.get("title") or ""),
        (listing.get("address") or ""),
        (listing.get("source_url") or ""),
    ]).lower()

    # Also check if pincode appears in the listing
    if pincode in searchable:
        return True

    # Check if any area keyword matches
    for kw in area_keywords:
        if kw in searchable:
            return True

    return False


async def get_property_listings(city: str, pincode: str, listing_type: str = "sale") -> list:
    """Aggregate listings from all sources with pincode filtering, dedup and quality checks."""
    import asyncio

    # Fetch from all sources concurrently
    results = await asyncio.gather(
        scrape_99acres(city, pincode, listing_type),
        scrape_magicbricks(city, pincode, listing_type),
        scrape_housing(city, pincode, listing_type),
        scrape_nobroker(city, pincode, listing_type),
        scrape_squareyards(city, pincode, listing_type),
        return_exceptions=True,
    )

    all_listings = []
    for result in results:
        if isinstance(result, list):
            all_listings.extend(result)

    # Filter listings to match the pincode's area
    area_keywords = _get_area_keywords(pincode)
    if area_keywords:
        filtered = [l for l in all_listings if _listing_matches_area(l, area_keywords, pincode)]
        all_listings = filtered  # strict filter — only area-matched results

    # Deduplicate
    unique_listings = _deduplicate_listings(all_listings)

    # Sort by price (listings with price first)
    unique_listings.sort(key=lambda x: (x.get("price") is None, x.get("price") or 0))

    # Cap results — pincode-level should not have hundreds of listings
    return unique_listings[:20]


# ──────────────────────────────────────────────────────────
# Buy vs Rent Calculator
# ──────────────────────────────────────────────────────────

def compute_buy_vs_rent(
    property_price: float,
    monthly_rent: float,
    appreciation_pct: float = 5.0,
    investment_return_pct: float = 10.0,
    years: int = 20,
    maintenance_pct: float = 1.0,
) -> dict:
    """
    Buy vs Rent analysis.

    Compares total cost of buying vs renting over N years,
    accounting for appreciation, opportunity cost, and maintenance.
    """
    buy_costs = []
    rent_costs = []

    down_payment = property_price * 0.20
    loan_amount = property_price * 0.80
    annual_rate = 0.085  # 8.5% home loan
    monthly_rate = annual_rate / 12
    tenure_months = years * 12

    # EMI calculation
    if monthly_rate > 0:
        emi = loan_amount * monthly_rate * ((1 + monthly_rate) ** tenure_months) / (
            ((1 + monthly_rate) ** tenure_months) - 1
        )
    else:
        emi = loan_amount / tenure_months

    # Year-by-year comparison
    cumulative_buy = down_payment
    cumulative_rent = 0.0
    current_rent = monthly_rent
    property_value = property_price

    for year in range(1, years + 1):
        annual_emi = emi * 12
        annual_maintenance = property_value * (maintenance_pct / 100)
        cumulative_buy += annual_emi + annual_maintenance

        annual_rent = current_rent * 12
        cumulative_rent += annual_rent

        property_value *= 1 + (appreciation_pct / 100)
        current_rent *= 1.05

        buy_costs.append({
            "year": year,
            "cumulative_cost": round(cumulative_buy, 0),
            "property_value": round(property_value, 0),
            "net_cost_buying": round(cumulative_buy - property_value, 0),
        })
        rent_costs.append({
            "year": year,
            "cumulative_cost": round(cumulative_rent, 0),
            "investment_value": round(
                cumulative_rent * (1 + investment_return_pct / 100) ** (years - year), 0
            ),
        })

    breakeven_year = None
    for i in range(len(buy_costs)):
        if buy_costs[i]["net_cost_buying"] < rent_costs[i]["cumulative_cost"]:
            breakeven_year = i + 1
            break

    return {
        "monthly_emi": round(emi, 0),
        "down_payment": round(down_payment, 0),
        "total_buy_cost": round(cumulative_buy, 0),
        "final_property_value": round(property_value, 0),
        "total_rent_cost": round(cumulative_rent, 0),
        "breakeven_year": breakeven_year,
        "recommendation": "BUY" if breakeven_year and breakeven_year <= 7 else "RENT",
        "buy_yearly": buy_costs,
        "rent_yearly": rent_costs,
    }
