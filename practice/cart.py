from prices import apply_discount, parse_price


def add_item(name, price_text, quantity=1, cart=None):
    if cart is None:
        cart = []
    cart.append({"name": name, "price": parse_price(price_text), "quantity": quantity})
    return cart


def total(cart, discount=0):
    items = sum(item["price"] * item["quantity"] for item in cart)
    items = apply_discount(items, discount)
    shipping = 0 if items >= 500 else 50
    return items + shipping
