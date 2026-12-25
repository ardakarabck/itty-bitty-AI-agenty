from cart import add_item, total
from prices import apply_discount, parse_price


def test_parse_price():
    assert parse_price("1,299.50 TL") == 1299.5


def test_discount():
    assert apply_discount(200, 10) == 180


def test_quantity_counts():
    cart = add_item("pen", "20 TL", quantity=3, cart=[])
    assert total(cart) == 110


def test_free_shipping_from_500():
    cart = add_item("lamp", "500 TL", cart=[])
    assert total(cart) == 500


def test_new_carts_start_empty():
    add_item("book", "90 TL")
    second = add_item("mug", "60 TL")
    assert len(second) == 1


def test_discount_before_shipping():
    cart = add_item("chair", "600 TL", cart=[])
    assert total(cart, discount=50) == 350
