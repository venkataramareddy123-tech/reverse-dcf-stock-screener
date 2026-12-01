def dcf_value(g, fcf0, shares, r=0.12, tg=0.04):
    """Value per share for a given 5-year growth rate g."""
    fcf = [fcf0 * (1 + g) ** t for t in range(1, 6)]
    pv = sum(f / (1 + r) ** t for t, f in enumerate(fcf, start=1))
    terminal = fcf[-1] * (1 + tg) / (r - tg)
    return (pv + terminal / (1 + r) ** 5) / shares


def implied_growth(price, fcf0, shares, r=0.12, tg=0.04):
    """Reverse DCF: the growth g at which the DCF value equals the price (bisection)."""
    low, high = -0.2, 0.6
    for i in range(60):
        mid = (low + high) / 2
        if dcf_value(mid, fcf0, shares, r, tg) < price:
            low = mid      # value too low -> growth must be higher
        else:
            high = mid     # value too high -> growth must be lower
    return mid


def label(gap, band=0.03):
    """gap = implied growth - actual growth."""
    if gap > band:
        return "Overvalued"
    if gap < -band:
        return "Undervalued"
    return "Fair"
