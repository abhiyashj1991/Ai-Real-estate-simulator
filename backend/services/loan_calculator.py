"""
Loan EMI Calculator

Calculates EMI, amortization schedule, total interest,
and compares across banks.
"""


# Current home loan rates (updated periodically)
BANK_RATES = [
    {"bank": "SBI", "rate": 8.50, "max_tenure": 30, "processing_fee_pct": 0.35, "max_loan_cr": 10},
    {"bank": "HDFC Bank", "rate": 8.75, "max_tenure": 30, "processing_fee_pct": 0.50, "max_loan_cr": 10},
    {"bank": "ICICI Bank", "rate": 8.75, "max_tenure": 30, "processing_fee_pct": 0.50, "max_loan_cr": 10},
    {"bank": "Axis Bank", "rate": 8.85, "max_tenure": 30, "processing_fee_pct": 1.00, "max_loan_cr": 5},
    {"bank": "Bank of Baroda", "rate": 8.40, "max_tenure": 30, "processing_fee_pct": 0.25, "max_loan_cr": 10},
    {"bank": "PNB", "rate": 8.45, "max_tenure": 30, "processing_fee_pct": 0.35, "max_loan_cr": 7},
    {"bank": "Kotak Mahindra", "rate": 8.85, "max_tenure": 20, "processing_fee_pct": 0.50, "max_loan_cr": 5},
    {"bank": "LIC Housing", "rate": 8.50, "max_tenure": 30, "processing_fee_pct": 0.50, "max_loan_cr": 10},
]


def calculate_emi(principal: float, annual_rate: float, tenure_years: int) -> dict:
    """
    Calculate EMI and full loan breakdown.

    Args:
        principal: Loan amount in INR
        annual_rate: Annual interest rate (e.g., 8.5 for 8.5%)
        tenure_years: Loan tenure in years
    """
    monthly_rate = annual_rate / 12 / 100
    months = tenure_years * 12

    if monthly_rate == 0:
        emi = principal / months
    else:
        emi = principal * monthly_rate * ((1 + monthly_rate) ** months) / (
            ((1 + monthly_rate) ** months) - 1
        )

    total_payment = emi * months
    total_interest = total_payment - principal

    # Amortization schedule (yearly)
    balance = principal
    amortization = []

    for year in range(1, tenure_years + 1):
        year_principal = 0
        year_interest = 0

        for _ in range(12):
            interest_component = balance * monthly_rate
            principal_component = emi - interest_component
            year_interest += interest_component
            year_principal += principal_component
            balance -= principal_component

        amortization.append({
            "year": year,
            "principal_paid": round(year_principal, 0),
            "interest_paid": round(year_interest, 0),
            "total_paid": round(year_principal + year_interest, 0),
            "outstanding_balance": round(max(balance, 0), 0),
        })

    # Income required (EMI should be <= 40% of monthly income)
    min_monthly_income = round(emi / 0.4, 0)
    min_annual_income = round(min_monthly_income * 12, 0)

    return {
        "loan_amount": round(principal, 0),
        "interest_rate": annual_rate,
        "tenure_years": tenure_years,
        "monthly_emi": round(emi, 0),
        "total_payment": round(total_payment, 0),
        "total_interest": round(total_interest, 0),
        "interest_to_principal_ratio": round(total_interest / principal, 2),
        "min_monthly_income_required": min_monthly_income,
        "min_annual_income_required": min_annual_income,
        "amortization": amortization,
    }


def calculate_with_downpayment(
    property_price: float,
    down_payment_pct: float = 20.0,
    annual_rate: float = 8.5,
    tenure_years: int = 20,
) -> dict:
    """Calculate loan details from property price and down payment."""
    down_payment = property_price * (down_payment_pct / 100)
    loan_amount = property_price - down_payment
    stamp_duty_pct = 6.0  # average for most states
    registration_pct = 1.0
    stamp_duty = property_price * (stamp_duty_pct / 100)
    registration = property_price * (registration_pct / 100)

    emi_details = calculate_emi(loan_amount, annual_rate, tenure_years)

    return {
        "property_price": round(property_price, 0),
        "down_payment": round(down_payment, 0),
        "down_payment_pct": down_payment_pct,
        "stamp_duty": round(stamp_duty, 0),
        "registration_charges": round(registration, 0),
        "total_upfront_cost": round(down_payment + stamp_duty + registration, 0),
        **emi_details,
    }


def compare_banks(loan_amount: float, tenure_years: int = 20) -> list:
    """Compare EMI across different banks."""
    comparisons = []
    for bank in BANK_RATES:
        if tenure_years > bank["max_tenure"]:
            continue
        if loan_amount > bank["max_loan_cr"] * 10_000_000:
            continue

        details = calculate_emi(loan_amount, bank["rate"], tenure_years)
        processing_fee = loan_amount * (bank["processing_fee_pct"] / 100)

        comparisons.append({
            "bank": bank["bank"],
            "interest_rate": bank["rate"],
            "monthly_emi": details["monthly_emi"],
            "total_interest": details["total_interest"],
            "total_payment": details["total_payment"],
            "processing_fee": round(processing_fee, 0),
            "effective_total_cost": round(details["total_payment"] + processing_fee, 0),
        })

    comparisons.sort(key=lambda x: x["effective_total_cost"])
    return comparisons
