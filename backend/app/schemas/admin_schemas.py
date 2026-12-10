"""Pydantic request and response schemas used by protected admin endpoints."""

import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator, model_validator, field_serializer
from app.core.timeutils import utc_iso


class AdminCategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    slug: Optional[str] = None
    display_order: int = 0


class AdminCategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, max_length=80)
    slug: Optional[str] = None
    display_order: Optional[int] = None


class AdminOrnamentCreate(BaseModel):
    category_id: int
    name: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    purity: Optional[str] = None
    approx_weight_grams: Optional[float] = None
    making_charge_note: Optional[str] = None
    is_visible: bool = True


class AdminOrnamentUpdate(BaseModel):
    category_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    purity: Optional[str] = None
    approx_weight_grams: Optional[float] = None
    making_charge_note: Optional[str] = None
    is_visible: Optional[bool] = None


class VisibilityUpdate(BaseModel):
    is_visible: bool


class AdminRateSet(BaseModel):
    metal: str = Field(pattern="^(gold|silver)$")
    rate_value: float = Field(gt=0)
    # Admin enters the full amount for 10 grams; it is stored unchanged.
    unit: str = "per 10 grams"
    purity_reference: Optional[str] = None


class AdminRateHistoryItem(BaseModel):
    id: int
    rate_value: float
    unit: str
    purity_reference: Optional[str] = None
    is_active: bool
    set_by_admin_id: Optional[int] = None
    created_at: object

    @field_serializer("created_at")
    def serialize_created_at(self, value):
        return utc_iso(value)


class EnquiryStatusUpdate(BaseModel):
    status: str = Field(pattern="^(new|read|resolved)$")


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class AdminProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, max_length=100)


class ShopSettingsUpdate(BaseModel):
    whatsapp_number: Optional[str] = Field(default=None, max_length=20)
    whatsapp_enabled: bool = False
    shop_address: Optional[str] = Field(default=None, max_length=1000)
    maps_url: Optional[str] = Field(default=None, max_length=1000)
    address_enabled: bool = False
    map_enabled: bool = False

    @field_validator("whatsapp_number")
    @classmethod
    def normalize_whatsapp_number(cls, value):
        if value is None or not value.strip():
            return None
        digits = re.sub(r"\\D", "", value)
        if digits.startswith("00"):
            digits = digits[2:]
        if len(digits) == 11 and digits.startswith("0"):
            digits = digits[1:]
        if len(digits) == 10:
            digits = "91" + digits
        if not 11 <= len(digits) <= 15:
            raise ValueError("Enter a valid WhatsApp number with country code")
        return digits

    @field_validator("maps_url")
    @classmethod
    def validate_maps_url(cls, value):
        if value and not value.strip().lower().startswith(("https://", "http://")):
            raise ValueError("Maps URL must start with http:// or https://")
        return value

    @model_validator(mode="after")
    def disable_whatsapp_without_number(self):
        if not self.whatsapp_number:
            self.whatsapp_enabled = False
        return self


class HomepageBannerCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    subtitle: Optional[str] = Field(default=None, max_length=300)
    button_text: Optional[str] = Field(default=None, max_length=60)
    button_link: Optional[str] = Field(default=None, max_length=500)
    display_order: int = Field(default=0, ge=0, le=4)
    is_active: bool = True


class HomepageBannerUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=150)
    subtitle: Optional[str] = Field(default=None, max_length=300)
    button_text: Optional[str] = Field(default=None, max_length=60)
    button_link: Optional[str] = Field(default=None, max_length=500)
    display_order: Optional[int] = Field(default=None, ge=0, le=4)
    is_active: Optional[bool] = None


class HomepageBannerReorder(BaseModel):
    banner_ids: list[int] = Field(min_length=1, max_length=5)
