"""Тести на межові випадки `calculate_order_total`.

Тестується лише публічна функція: тести перевіряють поведінку і не залежать
від того, як модуль влаштований всередині. Очікувані значення пораховані
вручну в коментарях.
"""

from legacy.pricing import calculate_order_total


def line(price, quantity):
    return {"price": price, "quantity": quantity}


# Порожні й некоректні позиції


def test_empty_order_in_local_region_costs_nothing():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_empty_order_in_national_region_still_pays_delivery():
    assert calculate_order_total([], "regular", None, "national") == 60.0


def test_item_with_zero_quantity_is_ignored():
    assert calculate_order_total([line(100, 0)], "regular", None, "local") == 0.0


def test_item_with_negative_quantity_is_ignored():
    assert calculate_order_total([line(100, -1)], "regular", None, "local") == 0.0


def test_item_with_negative_price_is_ignored():
    assert calculate_order_total([line(-100, 1)], "regular", None, "local") == 0.0


def test_item_with_zero_price_is_ignored():
    assert calculate_order_total([line(0, 5), line(30, 1)], "regular", None, "local") == 30.0


def test_negative_price_does_not_reduce_other_lines():
    items = [line(100, 1), line(-50, 1)]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_single_item_with_quantity_one_is_its_price():
    assert calculate_order_total([line(100, 1)], "regular", None, "local") == 100.0


def test_lines_are_summed():
    items = [line(100, 1), line(50, 2)]

    assert calculate_order_total(items, "regular", None, "local") == 200.0


# Знижка за кількістю


def test_nine_items_do_not_get_bulk_discount():
    assert calculate_order_total([line(10, 9)], "regular", None, "local") == 90.0


def test_ten_items_get_bulk_discount():
    # 10 * 10 = 100, мінус 5 відсотків = 95
    assert calculate_order_total([line(10, 10)], "regular", None, "local") == 95.0


def test_bulk_discount_is_counted_per_line_not_per_order():
    items = [line(10, 5), line(10, 5)]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_bulk_discount_comes_before_customer_discount():
    # 60 * 10 = 600, мінус 5 відсотків = 570, звичайний клієнт далі -5 відсотків = 541.5
    assert calculate_order_total([line(60, 10)], "regular", None, "local") == 541.5


# Знижка за типом клієнта: regular


def test_regular_at_500_has_no_discount():
    assert calculate_order_total([line(500, 1)], "regular", None, "local") == 500.0


def test_regular_above_500_gets_five_percent():
    assert calculate_order_total([line(600, 1)], "regular", None, "local") == 570.0


def test_regular_at_1000_gets_only_five_percent():
    assert calculate_order_total([line(1000, 1)], "regular", None, "local") == 950.0


def test_regular_above_1000_gets_ten_percent():
    assert calculate_order_total([line(1100, 1)], "regular", None, "local") == 990.0


# vip


def test_vip_at_500_has_no_discount():
    assert calculate_order_total([line(500, 1)], "vip", None, "local") == 500.0


def test_vip_above_500_gets_ten_percent():
    assert calculate_order_total([line(600, 1)], "vip", None, "local") == 540.0


def test_vip_at_1000_gets_only_ten_percent():
    assert calculate_order_total([line(1000, 1)], "vip", None, "local") == 900.0


def test_vip_above_1000_gets_fifteen_percent():
    assert calculate_order_total([line(1100, 1)], "vip", None, "local") == 935.0


# staff


def test_staff_at_500_has_no_discount():
    assert calculate_order_total([line(500, 1)], "staff", None, "local") == 500.0


def test_staff_above_500_gets_fifteen_percent():
    assert calculate_order_total([line(600, 1)], "staff", None, "local") == 510.0


def test_staff_at_1000_gets_only_fifteen_percent():
    assert calculate_order_total([line(1000, 1)], "staff", None, "local") == 850.0


def test_staff_above_1000_gets_twenty_percent():
    assert calculate_order_total([line(1100, 1)], "staff", None, "local") == 880.0


# Невідомий тип клієнта


def test_unknown_customer_type_gets_no_discount_above_500():
    assert calculate_order_total([line(600, 1)], "guest", None, "local") == 600.0


def test_unknown_customer_type_gets_no_discount_above_1000():
    assert calculate_order_total([line(1100, 1)], "guest", None, "local") == 1100.0


# Промокоди


def test_welcome_promo_gives_five_percent():
    assert calculate_order_total([line(200, 1)], "regular", "WELCOME", "local") == 190.0


def test_spring_promo_at_300_does_nothing():
    assert calculate_order_total([line(300, 1)], "regular", "SPRING", "local") == 300.0


def test_spring_promo_above_300_takes_off_fifty():
    assert calculate_order_total([line(400, 1)], "regular", "SPRING", "local") == 350.0


def test_unknown_promo_code_does_nothing():
    assert calculate_order_total([line(400, 1)], "regular", "BOGUS", "local") == 400.0


def test_promo_codes_are_case_sensitive():
    assert calculate_order_total([line(400, 1)], "regular", "spring", "local") == 400.0


def test_spring_promo_is_applied_after_customer_discount():
    # 600 -> 570 (regular, 5 відсотків) -> 520
    assert calculate_order_total([line(600, 1)], "regular", "SPRING", "local") == 520.0


def test_spring_promo_just_above_threshold_takes_off_fifty():
    assert calculate_order_total([line(310, 1)], "regular", "SPRING", "local") == 260.0


def test_welcome_promo_is_applied_after_customer_discount():
    # 600 -> 540 (vip, 10 відсотків) -> 513
    assert calculate_order_total([line(600, 1)], "vip", "WELCOME", "local") == 513.0


# Доставка (клієнт guest, щоб знижки не заважали)


def test_local_delivery_is_free():
    assert calculate_order_total([line(100, 1)], "guest", None, "local") == 100.0


def test_national_delivery_costs_sixty_up_to_800():
    assert calculate_order_total([line(800, 1)], "guest", None, "national") == 860.0


def test_national_delivery_is_free_above_800():
    assert calculate_order_total([line(801, 1)], "guest", None, "national") == 801.0


def test_international_delivery_costs_150_up_to_800():
    assert calculate_order_total([line(800, 1)], "guest", None, "international") == 950.0


def test_international_delivery_costs_100_above_800():
    assert calculate_order_total([line(801, 1)], "guest", None, "international") == 901.0


def test_unknown_region_is_charged_as_international():
    assert calculate_order_total([line(100, 1)], "guest", None, "mars") == 250.0


def test_free_delivery_threshold_uses_total_after_discounts():
    # 840 -> 798 після знижки regular, це не більше 800, тож доставка 60
    assert calculate_order_total([line(840, 1)], "regular", None, "national") == 858.0


# Округлення


def test_result_is_rounded_to_two_decimals():
    assert calculate_order_total([line(33.333, 1)], "regular", None, "local") == 33.33


def test_float_noise_is_rounded_away():
    assert calculate_order_total([line(0.1, 3)], "regular", None, "local") == 0.3


# Межі на одну копійку вище порогів


def test_regular_just_above_500_gets_discount():
    assert calculate_order_total([line(501, 1)], "regular", None, "local") == 475.95


def test_regular_just_above_1000_gets_ten_percent():
    assert calculate_order_total([line(1001, 1)], "regular", None, "local") == 900.9


def test_vip_just_above_500_gets_discount():
    assert calculate_order_total([line(501, 1)], "vip", None, "local") == 450.9


def test_vip_just_above_1000_gets_fifteen_percent():
    assert calculate_order_total([line(1001, 1)], "vip", None, "local") == 850.85


def test_staff_just_above_500_gets_discount():
    assert calculate_order_total([line(501, 1)], "staff", None, "local") == 425.85


def test_staff_just_above_1000_gets_twenty_percent():
    assert calculate_order_total([line(1001, 1)], "staff", None, "local") == 800.8


def test_spring_promo_at_301_takes_off_fifty():
    assert calculate_order_total([line(301, 1)], "regular", "SPRING", "local") == 251.0
