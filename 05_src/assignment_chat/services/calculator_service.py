def calculate_monthly_payment(principal: float, annual_rate: float, term_years: int) -> str:
    if principal <= 0 or term_years <= 0:
        return "Error: principal and term must be positive values."
    if annual_rate < 0:
        return "Error: interest rate cannot be negative."

    monthly_rate = (annual_rate / 100) / 12
    n = term_years * 12

    if monthly_rate == 0:
        payment = principal / n
    else:
        payment = principal * (monthly_rate * (1 + monthly_rate) ** n) / ((1 + monthly_rate) ** n - 1)

    return (
        f"Loan details:\n"
        f"  Principal:      ${principal:,.2f}\n"
        f"  Annual rate:    {annual_rate}%\n"
        f"  Term:           {term_years} years ({n} months)\n"
        f"\n"
        f"Monthly payment: ${payment:,.2f}"
    )


def calculate_total_interest(principal: float, annual_rate: float, term_years: int) -> str:
    if principal <= 0 or term_years <= 0:
        return "Error: principal and term must be positive values."
    if annual_rate < 0:
        return "Error: interest rate cannot be negative."

    monthly_rate = (annual_rate / 100) / 12
    n = term_years * 12

    if monthly_rate == 0:
        total_interest = 0.0
    else:
        payment = principal * (monthly_rate * (1 + monthly_rate) ** n) / ((1 + monthly_rate) ** n - 1)
        total_interest = (payment * n) - principal

    total_paid = principal + total_interest

    return (
        f"Loan details:\n"
        f"  Principal:      ${principal:,.2f}\n"
        f"  Annual rate:    {annual_rate}%\n"
        f"  Term:           {term_years} years\n"
        f"\n"
        f"Total interest paid: ${total_interest:,.2f}\n"
        f"Total amount paid:   ${total_paid:,.2f}"
    )