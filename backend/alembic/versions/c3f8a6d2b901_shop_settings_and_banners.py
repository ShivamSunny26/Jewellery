"""Create the shop settings and homepage banner tables.

Revision ID: c3f8a6d2b901
Revises: 7c77ef4180df
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3f8a6d2b901"
down_revision: Union[str, Sequence[str], None] = "7c77ef4180df"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _table_names() -> set[str]:
    return set(sa.inspect(op.get_bind()).get_table_names())


def _add_missing_shop_settings_columns() -> None:
    inspector = sa.inspect(op.get_bind())
    existing = {column["name"] for column in inspector.get_columns("shop_settings")}
    required = [
        sa.Column("whatsapp_number", sa.String(length=20), nullable=True),
        sa.Column("whatsapp_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("shop_address", sa.Text(), nullable=True),
        sa.Column("maps_url", sa.String(length=1000), nullable=True),
        sa.Column("address_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("map_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    ]
    for column in required:
        if column.name not in existing:
            op.add_column("shop_settings", column)


def upgrade() -> None:
    """Create missing tables and safely complete older shop_settings tables."""
    tables = _table_names()

    if "shop_settings" not in tables:
        op.create_table(
            "shop_settings",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("whatsapp_number", sa.String(length=20), nullable=True),
            sa.Column("whatsapp_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("shop_address", sa.Text(), nullable=True),
            sa.Column("maps_url", sa.String(length=1000), nullable=True),
            sa.Column("address_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("map_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("updated_at", sa.DateTime(), nullable=True),
        )
    else:
        _add_missing_shop_settings_columns()

    if "homepage_banners" not in tables:
        op.create_table(
            "homepage_banners",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("title", sa.String(length=150), nullable=False),
            sa.Column("subtitle", sa.String(length=300), nullable=True),
            sa.Column("button_text", sa.String(length=60), nullable=True),
            sa.Column("button_link", sa.String(length=500), nullable=True),
            sa.Column("image_url", sa.String(length=1000), nullable=True),
            sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("created_at", sa.DateTime(), nullable=True),
            sa.Column("updated_at", sa.DateTime(), nullable=True),
        )
        op.create_index(
            "ix_homepage_banners_is_active",
            "homepage_banners",
            ["is_active"],
            unique=False,
        )

    # Keep a predictable singleton row for the public settings resolver.
    bind = op.get_bind()
    bind.execute(
        sa.text(
            """
            INSERT INTO shop_settings
                (id, whatsapp_enabled, address_enabled, map_enabled)
            SELECT 1, :disabled, :disabled, :disabled
            WHERE NOT EXISTS (
                SELECT 1 FROM shop_settings WHERE id = 1
            )
            """
        ),
        {"disabled": False},
    )


def downgrade() -> None:
    """Intentionally preserve shop settings and banner data on downgrade.

    These tables may have existed before this migration ran on an older
    deployment. Dropping them could destroy live business configuration.
    """
    pass
