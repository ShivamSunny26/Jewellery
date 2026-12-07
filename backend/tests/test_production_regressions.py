from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.schemas.schemas import EnquiryCreate
from app.routes.public.public_rates import _to_rate_info


@pytest.mark.parametrize(
    "payload",
    [
        {"customer_name": "   ", "customer_phone": "9876543210"},
        {"customer_name": "Asha", "customer_phone": "       "},
    ],
)
def test_enquiry_rejects_whitespace_only_required_fields(payload):
    with pytest.raises(ValidationError):
        EnquiryCreate(**payload)


def test_enquiry_normalizes_required_text_and_optional_message():
    enquiry = EnquiryCreate(
        customer_name="  Asha Rao  ",
        customer_phone=" 9876543210 ",
        message="   ",
    )
    assert enquiry.customer_name == "Asha Rao"
    assert enquiry.customer_phone == "9876543210"
    assert enquiry.message is None


def test_legacy_rate_unit_is_described_as_per_ten_grams_without_conversion():
    row = SimpleNamespace(
        rate_value=133450,
        unit="per gram",
        purity_reference="22K",
        created_at=datetime(2026, 12, 7, tzinfo=timezone.utc),
    )
    info = _to_rate_info(row)
    assert info.rate_value == 133450
    assert info.unit == "per 10 grams"
    assert info.purity_reference == "22K"
