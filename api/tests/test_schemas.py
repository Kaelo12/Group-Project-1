"""Unit tests for request validation (User Story 12: input validation and error handling).

These tests only use the Pydantic schemas, so they run without MySQL:
    pytest api/tests/test_schemas.py -v
"""
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from ..schemas import orders, order_details, payments, promotions, reviews


# ---------- Reviews: score must be 1-5 (User Story 14) ----------

@pytest.mark.parametrize("score", [1, 3, 5])
def test_review_accepts_valid_score(score):
    review = reviews.ReviewCreate(customer_id=1, menu_item_id=2, score=score,
                                  review_text="Great food")
    assert review.score == score


@pytest.mark.parametrize("score", [0, 6, -1])
def test_review_rejects_score_out_of_range(score):
    with pytest.raises(ValidationError):
        reviews.ReviewCreate(customer_id=1, menu_item_id=2, score=score)


def test_review_update_allows_partial_data():
    update = reviews.ReviewUpdate(review_text="Changed my mind")
    assert update.model_dump(exclude_unset=True) == {"review_text": "Changed my mind"}


# ---------- Promotions: discount must be 0-100% (User Stories 15, 16) ----------

def test_promotion_accepts_valid_discount():
    promo = promotions.PromotionCreate(code="SAVE10",
                                       expiration_date=datetime.now() + timedelta(days=7),
                                       discount_percent=Decimal("10"))
    assert promo.discount_percent == Decimal("10")


@pytest.mark.parametrize("discount", ["-5", "150"])
def test_promotion_rejects_invalid_discount(discount):
    with pytest.raises(ValidationError):
        promotions.PromotionCreate(code="BAD", expiration_date=datetime.now(),
                                   discount_percent=Decimal(discount))


# ---------- Orders (User Stories 5, 9, 11) ----------

def test_order_create_defaults_to_takeout():
    order = orders.OrderCreate(customer_id=1)
    assert order.order_type == "takeout"
    assert order.promotion_id is None


def test_order_create_requires_customer():
    with pytest.raises(ValidationError):
        orders.OrderCreate(order_type="delivery")


def test_order_status_update_only_sends_status():
    # Chef updates status without touching any other field
    update = orders.OrderUpdate(status="preparing")
    assert update.model_dump(exclude_unset=True) == {"status": "preparing"}


def test_order_detail_requires_quantity_and_menu_item():
    with pytest.raises(ValidationError):
        order_details.OrderDetailCreate(order_id=1, unit_price=Decimal("9.99"))


# ---------- Payments: card data (User Stories 7, 8) ----------

def test_payment_stores_only_last_four_card_digits():
    payment = payments.PaymentCreate(order_id=1, amount=Decimal("25.50"),
                                     payment_type="card", card_holder_name="Jane Doe",
                                     card_last_four="4242")
    assert payment.card_last_four == "4242"


@pytest.mark.parametrize("digits", ["42", "4242424242424242"])
def test_payment_rejects_full_or_short_card_number(digits):
    with pytest.raises(ValidationError):
        payments.PaymentCreate(order_id=1, amount=Decimal("25.50"),
                               payment_type="card", card_last_four=digits)


def test_cash_payment_needs_no_card_details():
    payment = payments.PaymentCreate(order_id=1, amount=Decimal("12.00"), payment_type="cash")
    assert payment.card_last_four is None