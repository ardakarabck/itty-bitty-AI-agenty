def parse_price(text):
    """Turn a price like '1,299.50 TL' into a number."""
    return float(text.replace("TL", "").replace(",", "."))


def apply_discount(price, percent):
    return price - percent
