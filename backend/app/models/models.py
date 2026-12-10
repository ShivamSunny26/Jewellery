"""SQLAlchemy table definitions for the jewellery store.

Relationships are declared here so CRUD queries can load related records with
joinedload and application code can navigate ORM relationships naturally.
"""

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    DECIMAL,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.core.timeutils import utcnow


class Admin(Base):
    """Administrator account and authentication metadata."""
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    last_login_at = Column(DateTime, nullable=True)

    rates = relationship("Rate", back_populates="admin")


class Category(Base):
    """A customer-facing jewellery category such as rings or necklaces."""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    display_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)

    ornaments = relationship(
        "Ornament", back_populates="category", cascade="all, delete-orphan"
    )


class Ornament(Base):
    """A jewellery catalogue item; customer display uses weight and purity, not price."""
    __tablename__ = "ornaments"

    id = Column(Integer, primary_key=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    purity = Column(String(20), nullable=True)
    approx_weight_grams = Column(DECIMAL(8, 2), nullable=True)
    making_charge_note = Column(String(255), nullable=True)
    is_visible = Column(Boolean, default=True, index=True)
    model_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    category = relationship("Category", back_populates="ornaments")
    media = relationship(
        "OrnamentMedia",
        back_populates="ornament",
        cascade="all, delete-orphan",
        order_by="OrnamentMedia.sort_order",
    )
    enquiries = relationship("Enquiry", back_populates="ornament")


class OrnamentMedia(Base):
    """An uploaded photo or 3D model associated with an ornament."""
    __tablename__ = "ornament_media"

    id = Column(Integer, primary_key=True)
    ornament_id = Column(Integer, ForeignKey("ornaments.id"), nullable=False, index=True)
    media_type = Column(Enum("photo", "model", name="media_type"), nullable=False)
    url = Column(String(500), nullable=False)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=utcnow)

    ornament = relationship("Ornament", back_populates="media")


class Rate(Base):
    """A historical or currently active gold/silver rate set by an admin."""
    __tablename__ = "rates"

    id = Column(Integer, primary_key=True)
    metal = Column(Enum("gold", "silver", name="metal_type"), nullable=False, index=True)
    rate_value = Column(DECIMAL(10, 2), nullable=False)
    unit = Column(String(20), default="per 10 grams")
    purity_reference = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=False, index=True)
    set_by_admin_id = Column(Integer, ForeignKey("admins.id"), nullable=True)
    created_at = Column(DateTime, default=utcnow)

    admin = relationship("Admin", back_populates="rates")


class Enquiry(Base):
    """A customer enquiry optionally linked to a catalogue ornament."""
    __tablename__ = "enquiries"

    id = Column(Integer, primary_key=True)
    ornament_id = Column(
        Integer, ForeignKey("ornaments.id"), nullable=True, index=True
    )
    customer_name = Column(String(100), nullable=False)
    customer_phone = Column(String(20), nullable=False)
    message = Column(Text, nullable=True)
    status = Column(
        Enum("new", "read", "resolved", name="enquiry_status"), default="new", index=True
    )
    created_at = Column(DateTime, default=utcnow)

    ornament = relationship("Ornament", back_populates="enquiries")


class ShopSettings(Base):
    """Singleton configuration for public shop contact and location details."""
    __tablename__ = "shop_settings"

    id = Column(Integer, primary_key=True, default=1)
    whatsapp_number = Column(String(20), nullable=True)
    whatsapp_enabled = Column(Boolean, default=False, nullable=False)
    shop_address = Column(Text, nullable=True)
    maps_url = Column(String(1000), nullable=True)
    address_enabled = Column(Boolean, default=False, nullable=False)
    map_enabled = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)


class HomepageBanner(Base):
    """A homepage carousel slide managed from the admin panel."""
    __tablename__ = "homepage_banners"

    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    subtitle = Column(String(300), nullable=True)
    button_text = Column(String(60), nullable=True)
    button_link = Column(String(500), nullable=True)
    image_url = Column(String(1000), nullable=True)
    display_order = Column(Integer, default=0, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)


class ProductEvent(Base):
    """Anonymous, privacy-minimised customer interactions used for ranking."""
    __tablename__ = "product_events"

    id = Column(Integer, primary_key=True)
    ornament_id = Column(Integer, ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(24), nullable=False, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False, index=True)
    metadata_json = Column("metadata", Text, nullable=True)


class Occasion(Base):
    """Admin-managed occasion taxonomy such as wedding or daily wear."""
    __tablename__ = "occasions"

    id = Column(Integer, primary_key=True)
    name = Column(String(80), unique=True, nullable=False)
    slug = Column(String(90), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    display_order = Column(Integer, default=0, nullable=False)


class ProductOccasion(Base):
    """Weighted relationship between a jewellery item and an occasion."""
    __tablename__ = "product_occasions"

    id = Column(Integer, primary_key=True)
    ornament_id = Column(Integer, ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False)
    occasion_id = Column(Integer, ForeignKey("occasions.id", ondelete="CASCADE"), nullable=False)
    relevance_weight = Column(DECIMAL(4, 3), default=1.0, nullable=False)
    assigned_by = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class RecommendationConfig(Base):
    """Admin-controlled behaviour for a recommendation slot."""
    __tablename__ = "recommendation_configs"

    id = Column(Integer, primary_key=True)
    slot_key = Column(String(100), unique=True, nullable=False, index=True)
    selection_mode = Column(String(16), default="hybrid", nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)
    max_products = Column(Integer, default=8, nullable=False)
    min_score = Column(DECIMAL(12, 4), default=0, nullable=False)
    updated_by = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow, nullable=False)


class RecommendationOverride(Base):
    """Admin pin/exclude rules; active date windows are optional."""
    __tablename__ = "recommendation_overrides"

    id = Column(Integer, primary_key=True)
    slot_key = Column(String(100), nullable=False, index=True)
    ornament_id = Column(Integer, ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(12), nullable=False)
    priority = Column(Integer, default=0, nullable=False)
    starts_at = Column(DateTime, nullable=True)
    ends_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)


class RecommendationScore(Base):
    """Last computed score breakdown, retained for admin diagnostics."""
    __tablename__ = "recommendation_scores"

    id = Column(Integer, primary_key=True)
    ornament_id = Column(Integer, ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False)
    slot_key = Column(String(100), nullable=False)
    score = Column(DECIMAL(12, 4), default=0, nullable=False)
    view_score = Column(DECIMAL(12, 4), default=0, nullable=False)
    wishlist_score = Column(DECIMAL(12, 4), default=0, nullable=False)
    enquiry_score = Column(DECIMAL(12, 4), default=0, nullable=False)
    purchase_score = Column(DECIMAL(12, 4), default=0, nullable=False)
    calculated_at = Column(DateTime, default=utcnow, nullable=False)
