def parse_price(text):
    """Turn a price like '1,299.50 TL' into a number."""
    text = text.replace("TL", "").strip()
    # Replace comma (thousands separator) with nothing, then dot stays as decimal
    text = text.replace(",", "")
    return float(text)


def apply_discount(price, percent):
    return price * (1 - percent / 100)
