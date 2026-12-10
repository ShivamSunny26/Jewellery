"""Pydantic schemas for public API requests and responses."""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, field_serializer
from app.core.timeutils import utc_iso


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str


class OrnamentCard(BaseModel):
    id: int
    name: str
    category: str
    purity: Optional[str] = None
    approx_weight_grams: Optional[float] = None
    thumbnail_url: Optional[str] = None


class OrnamentDetail(BaseModel):
    id: int
    name: str
    category: str
    description: Optional[str] = None
    purity: Optional[str] = None
    approx_weight_grams: Optional[float] = None
    making_charge_note: Optional[str] = None
    model_url: Optional[str] = None
    photos: List[str] = []


class OrnamentList(BaseModel):
    items: List[OrnamentCard]
    total: int
    page: int
    page_size: int
    pages: int


class RateInfo(BaseModel):
    rate_value: float
    unit: str
    purity_reference: Optional[str] = None
    updated_at: datetime

    @field_serializer("updated_at")
    def serialize_updated_at(self, value: datetime) -> str:
        return utc_iso(value)


class CurrentRates(BaseModel):
    gold: Optional[RateInfo] = None
    silver: Optional[RateInfo] = None


class RatePoint(BaseModel):
    date: str
    rate_value: float


class RateHistory(BaseModel):
    gold: List[RatePoint] = []
    silver: List[RatePoint] = []


class EnquiryCreate(BaseModel):
    ornament_id: Optional[int] = None
    customer_name: str = Field(min_length=1, max_length=100)
    customer_phone: str = Field(min_length=7, max_length=20)
    message: Optional[str] = Field(default=None, max_length=2000)
    # Anonymous browser session lets a successful product enquiry contribute to ranking.
    session_id: Optional[str] = Field(default=None, min_length=16, max_length=64, pattern=r"^[A-Za-z0-9_-]{16,64}$")

    @field_validator("customer_name", "customer_phone", mode="before")
    @classmethod
    def strip_required_text(cls, value):
        if isinstance(value, str):
            value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank")
        return value

    @field_validator("message", mode="before")
    @classmethod
    def normalize_message(cls, value):
        if isinstance(value, str):
            value = value.strip()
        return value or None


class EnquiryOut(BaseModel):
    id: int
    ornament_id: Optional[int] = None
    ornament_name: Optional[str] = None
    customer_name: str
    customer_phone: str
    message: Optional[str] = None
    status: str
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        return utc_iso(value)


class AdminLogin(BaseModel):
    username: str
    password: str


class AdminProfile(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    full_name: Optional[str] = None
    last_login_at: Optional[datetime] = None

    @field_serializer("last_login_at")
    def serialize_last_login_at(self, value: Optional[datetime]) -> Optional[str]:
        return utc_iso(value)
