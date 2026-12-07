"""Strawberry GraphQL types and resolvers for aggregated customer homepage data."""

from datetime import datetime
from typing import Optional

import strawberry
from strawberry.types import Info
from fastapi import Depends
from sqlalchemy.orm import Session, joinedload
from strawberry.fastapi import GraphQLRouter

from app.core.database import get_db
from app.models.models import Category, HomepageBanner, Ornament, Rate
from app.crud.shop_settings import get_or_create_settings


@strawberry.type
class CategoryType:
    id: int
    name: str
    slug: str


@strawberry.type
class BannerType:
    id: int
    title: str
    subtitle: Optional[str]
    button_text: Optional[str]
    button_link: Optional[str]
    image_url: Optional[str]
    display_order: int


@strawberry.type
class OrnamentType:
    id: int
    name: str
    category: str
    purity: Optional[str]
    approx_weight_grams: Optional[float]
    thumbnail_url: Optional[str]


@strawberry.type
class RateInfoType:
    rate_value: float
    unit: str
    purity_reference: Optional[str]
    updated_at: datetime


@strawberry.type
class CurrentRatesType:
    gold: Optional[RateInfoType]
    silver: Optional[RateInfoType]


@strawberry.type
class ShopSettingsType:
    whatsapp_number: Optional[str]
    whatsapp_enabled: bool
    shop_address: Optional[str]
    maps_url: Optional[str]
    address_enabled: bool
    map_enabled: bool


@strawberry.type
class CategoryCollectionType:
    category: CategoryType
    ornaments: list[OrnamentType]


@strawberry.type
class HomepageType:
    categories: list[CategoryType]
    category_collections: list[CategoryCollectionType]
    newest_ornaments: list[OrnamentType]
    banners: list[BannerType]
    current_rates: CurrentRatesType
    shop_settings: Optional[ShopSettingsType]


def _rate_info(rate: Optional[Rate]) -> Optional[RateInfoType]:
    if rate is None:
        return None
    return RateInfoType(
        rate_value=float(rate.rate_value),
        unit=rate.unit,
        purity_reference=rate.purity_reference,
        updated_at=rate.created_at,
    )


def _ornament_card(ornament: Ornament) -> OrnamentType:
    thumbnail = next(
        (media.url for media in ornament.media if media.media_type == "photo"),
        None,
    )
    return OrnamentType(
        id=ornament.id,
        name=ornament.name,
        category=ornament.category.name if ornament.category else "",
        purity=ornament.purity,
        approx_weight_grams=(
            float(ornament.approx_weight_grams)
            if ornament.approx_weight_grams is not None
            else None
        ),
        thumbnail_url=thumbnail,
    )


@strawberry.type
class Query:
    @strawberry.field
    def homepage(self, info: Info, newest_ornaments_limit: int = 6) -> HomepageType:
        # Keep the aggregate query bounded even if a client requests a large value.
        limit = max(1, min(newest_ornaments_limit, 12))
        db: Session = info.context["db"]

        categories = (
            db.query(Category)
            .order_by(Category.display_order, Category.name)
            .all()
        )
        visible_ornaments = (
            db.query(Ornament)
            .options(joinedload(Ornament.media), joinedload(Ornament.category))
            .filter(Ornament.is_visible.is_(True))
            .order_by(Ornament.created_at.desc(), Ornament.id.desc())
            .limit(200)
            .all()
        )
        ornaments = visible_ornaments[:limit]
        category_collections = []
        for category in categories:
            category_items = [
                row for row in visible_ornaments
                if row.category_id == category.id
            ][:8]
            if category_items:
                category_collections.append(
                    CategoryCollectionType(
                        category=CategoryType(
                            id=category.id,
                            name=category.name,
                            slug=category.slug,
                        ),
                        ornaments=[_ornament_card(row) for row in category_items],
                    )
                )
        banners = (
            db.query(HomepageBanner)
            .filter(
                HomepageBanner.is_active.is_(True),
                HomepageBanner.image_url.isnot(None),
            )
            .order_by(HomepageBanner.display_order, HomepageBanner.id)
            .limit(5)
            .all()
        )
        gold = (
            db.query(Rate)
            .filter(Rate.metal == "gold", Rate.is_active.is_(True))
            .first()
        )
        silver = (
            db.query(Rate)
            .filter(Rate.metal == "silver", Rate.is_active.is_(True))
            .first()
        )
        # The homepage must always receive a settings object. Older databases may\n        # not have had the singleton row created yet.\n        settings = get_or_create_settings(db)

        return HomepageType(
            categories=[
                CategoryType(id=row.id, name=row.name, slug=row.slug)
                for row in categories
            ],
            category_collections=category_collections,
            newest_ornaments=[_ornament_card(row) for row in ornaments],
            banners=[
                BannerType(
                    id=row.id,
                    title=row.title,
                    subtitle=row.subtitle,
                    button_text=row.button_text,
                    button_link=row.button_link,
                    image_url=row.image_url,
                    display_order=row.display_order,
                )
                for row in banners
            ],
            current_rates=CurrentRatesType(
                gold=_rate_info(gold),
                silver=_rate_info(silver),
            ),
            shop_settings=(
                ShopSettingsType(
                    whatsapp_number=(
                        settings.whatsapp_number if settings.whatsapp_enabled else None
                    ),
                    whatsapp_enabled=settings.whatsapp_enabled,
                    shop_address=(
                        settings.shop_address if settings.address_enabled else None
                    ),
                    maps_url=settings.maps_url if settings.map_enabled else None,
                    address_enabled=settings.address_enabled,
                    map_enabled=settings.map_enabled,
                )
                if settings
                else None
            ),
        )


schema = strawberry.Schema(query=Query)


def get_graphql_context(db: Session = Depends(get_db)):
    return {"db": db}


graphql_router = GraphQLRouter(schema, context_getter=get_graphql_context)
