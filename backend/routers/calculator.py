from fastapi import APIRouter, Query
from services.loan_calculator import calculate_emi, calculate_with_downpayment, compare_banks

router = APIRouter(prefix="/api/calculator", tags=["Calculator"])


@router.get("/emi")
async def emi(
    loan_amount: float = Query(..., description="Loan amount in INR"),
    interest_rate: float = Query(8.5, description="Annual interest rate %"),
    tenure_years: int = Query(20, description="Loan tenure in years"),
):
    """Calculate EMI and amortization schedule."""
    return calculate_emi(loan_amount, interest_rate, tenure_years)


@router.get("/full-calculation")
async def full_calculation(
    property_price: float = Query(..., description="Property price in INR"),
    down_payment_pct: float = Query(20.0, description="Down payment %"),
    interest_rate: float = Query(8.5, description="Annual interest rate %"),
    tenure_years: int = Query(20, description="Loan tenure in years"),
):
    """Full loan calculation from property price including stamp duty."""
    return calculate_with_downpayment(property_price, down_payment_pct, interest_rate, tenure_years)


@router.get("/compare-banks")
async def bank_comparison(
    loan_amount: float = Query(..., description="Loan amount in INR"),
    tenure_years: int = Query(20, description="Loan tenure in years"),
):
    """Compare EMI across different banks."""
    return compare_banks(loan_amount, tenure_years)
