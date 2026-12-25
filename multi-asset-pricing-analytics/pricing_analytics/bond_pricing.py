"""Plain-vanilla fixed-rate bond calculations using Decimal arithmetic."""
from decimal import Decimal
D = Decimal

def coupon_payment(face: Decimal, annual_coupon_rate: Decimal, frequency: int = 2) -> Decimal:
    if face <= 0 or annual_coupon_rate < 0 or frequency <= 0:
        raise ValueError("face and frequency must be positive; coupon rate cannot be negative")
    return face * annual_coupon_rate / D(frequency)

def dirty_price(face: Decimal, annual_coupon_rate: Decimal, yield_rate: Decimal,
                periods: int, frequency: int = 2) -> Decimal:
    if face <= 0 or periods <= 0 or frequency <= 0 or yield_rate <= D("-0.99"):
        raise ValueError("invalid bond pricing inputs")
    coupon = coupon_payment(face, annual_coupon_rate, frequency)
    rate = yield_rate / D(frequency)
    return sum((coupon / (D(1) + rate) ** t for t in range(1, periods + 1)), D(0)) + face / (D(1) + rate) ** periods

def accrued_interest(face: Decimal, annual_coupon_rate: Decimal, fraction_elapsed: Decimal,
                     frequency: int = 2) -> Decimal:
    if not D(0) <= fraction_elapsed <= D(1):
        raise ValueError("fraction_elapsed must be between zero and one")
    return coupon_payment(face, annual_coupon_rate, frequency) * fraction_elapsed

def clean_price(dirty: Decimal, accrued: Decimal) -> Decimal:
    result = dirty - accrued
    if result < 0:
        raise ValueError("accrued interest cannot exceed dirty price")
    return result

def yield_to_maturity(target_price: Decimal, face: Decimal, annual_coupon_rate: Decimal,
                      periods: int, frequency: int = 2, *, tolerance: Decimal = D("0.0000001")) -> Decimal:
    """Solve annual nominal YTM by bisection for regular coupon periods."""
    if target_price <= 0 or tolerance <= 0:
        raise ValueError("target_price and tolerance must be positive")
    low, high = D("-0.9"), D("5")
    for _ in range(300):
        mid = (low + high) / 2
        value = dirty_price(face, annual_coupon_rate, mid, periods, frequency)
        if abs(value - target_price) <= tolerance:
            return mid
        if value > target_price:
            low = mid
        else:
            high = mid
    return (low + high) / 2
