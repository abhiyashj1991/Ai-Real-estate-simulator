from sqlalchemy import Column, Integer, String, Float, Date, DateTime, Text, Index
from sqlalchemy.sql import func
from db.database import Base


class PincodeMaster(Base):
    __tablename__ = "pincode_master"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(6), index=True, nullable=False)
    area_name = Column(String(255))
    city = Column(String(100))
    district = Column(String(100))
    state = Column(String(100))
    latitude = Column(Float)
    longitude = Column(Float)

    __table_args__ = (Index("ix_pincode_city", "pincode", "city"),)


class PriceHistory(Base):
    __tablename__ = "price_history"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(6), index=True, nullable=False)
    date = Column(Date, nullable=False)
    avg_price_sqft = Column(Float)
    min_price_sqft = Column(Float)
    max_price_sqft = Column(Float)
    property_type = Column(String(50))  # residential, commercial
    source = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())


class PropertyListing(Base):
    __tablename__ = "property_listings"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(6), index=True, nullable=False)
    title = Column(String(500))
    price = Column(Float)
    size_sqft = Column(Float)
    price_per_sqft = Column(Float)
    property_type = Column(String(50))  # 1BHK, 2BHK, 3BHK, villa, plot
    bedrooms = Column(Integer)
    bathrooms = Column(Integer)
    listing_type = Column(String(10))  # sale, rent
    builder = Column(String(200))
    project_name = Column(String(200))
    address = Column(Text)
    source = Column(String(100))
    source_url = Column(Text)
    listed_date = Column(Date)
    scraped_at = Column(DateTime, server_default=func.now())


class RegistryTransaction(Base):
    __tablename__ = "registry_transactions"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(6), index=True, nullable=False)
    date = Column(Date, nullable=False)
    units_sold = Column(Integer)
    avg_transaction_price = Column(Float)
    total_transaction_value = Column(Float)
    property_type = Column(String(50))
    source = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())


class AreaActivityScore(Base):
    __tablename__ = "area_activity_scores"

    id = Column(Integer, primary_key=True, index=True)
    pincode = Column(String(6), index=True, unique=True, nullable=False)
    restaurant_count = Column(Integer, default=0)
    atm_count = Column(Integer, default=0)
    bank_count = Column(Integer, default=0)
    school_count = Column(Integer, default=0)
    hospital_count = Column(Integer, default=0)
    grocery_count = Column(Integer, default=0)
    transit_count = Column(Integer, default=0)
    overall_score = Column(Float)  # 0-100
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class LoanRate(Base):
    __tablename__ = "loan_rates"

    id = Column(Integer, primary_key=True, index=True)
    bank_name = Column(String(100), nullable=False)
    interest_rate = Column(Float, nullable=False)
    max_tenure_years = Column(Integer)
    processing_fee_pct = Column(Float)
    max_loan_amount = Column(Float)
    updated_at = Column(DateTime, server_default=func.now())
