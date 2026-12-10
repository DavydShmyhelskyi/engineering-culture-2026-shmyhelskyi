"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Поведінку фіксують
тести в `tests/legacy/`, тому рефакторинг не міняє жодного результату.
"""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

LARGE_ORDER_THRESHOLD = 1000
MEDIUM_ORDER_THRESHOLD = 500
# Для кожного типу клієнта: знижка на велике і на середнє замовлення.
CUSTOMER_DISCOUNTS = {
    "regular": (0.1, 0.05),
    "vip": (0.15, 0.1),
    "staff": (0.2, 0.15),
}

WELCOME_DISCOUNT = 0.05
SPRING_MIN_TOTAL = 300
SPRING_DISCOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
INTERNATIONAL_DISCOUNTED_DELIVERY = 100


def _line_total(item):
    """Вартість одного рядка замовлення з оптовою знижкою."""
    if item["quantity"] <= 0 or item["price"] <= 0:
        return 0
    line = item["price"] * item["quantity"]
    if item["quantity"] >= BULK_QUANTITY:
        line = line - line * BULK_DISCOUNT
    return line


def _apply_customer_discount(total, customer_type):
    """Знижка за типом клієнта: невідомий тип знижки не отримує."""
    if customer_type not in CUSTOMER_DISCOUNTS:
        return total
    large, medium = CUSTOMER_DISCOUNTS[customer_type]
    if total > LARGE_ORDER_THRESHOLD:
        return total - total * large
    if total > MEDIUM_ORDER_THRESHOLD:
        return total - total * medium
    return total


def _apply_promo_code(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT
    if promo_code == "SPRING" and total > SPRING_MIN_TOTAL:
        total = total - SPRING_DISCOUNT
    return total


def _delivery_cost(total, region):
    if region == "local":
        return 0
    free = total > FREE_DELIVERY_THRESHOLD
    if region == "national":
        return 0 if free else NATIONAL_DELIVERY
    return INTERNATIONAL_DISCOUNTED_DELIVERY if free else INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        total = total + _line_total(item)

    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total = total + _delivery_cost(total, region)

    return round(max(total, 0), 2)
