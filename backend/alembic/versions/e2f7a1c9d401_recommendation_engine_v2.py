"""Create recommendation engine V2 tables.

Revision ID: e2f7a1c9d401
Revises: d4e8b9f0a712
"""
from alembic import op
import sqlalchemy as sa

revision = "e2f7a1c9d401"
down_revision = "d4e8b9f0a712"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("product_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ornament_id", sa.Integer(), sa.ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("event_type", sa.String(24), nullable=False),
        sa.Column("session_id", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("metadata", sa.Text(), nullable=True),
        sa.CheckConstraint("event_type IN ('view','wishlist_add','wishlist_remove','enquiry','purchase')", name="ck_product_events_type"),
    )
    op.create_index("ix_product_events_ornament_id", "product_events", ["ornament_id"])
    op.create_index("ix_product_events_event_type", "product_events", ["event_type"])
    op.create_index("ix_product_events_session_id", "product_events", ["session_id"])
    op.create_index("ix_product_events_created_at", "product_events", ["created_at"])
    op.create_index("ix_product_events_type_created", "product_events", ["event_type", "created_at"])

    op.create_table("occasions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(80), nullable=False, unique=True),
        sa.Column("slug", sa.String(90), nullable=False, unique=True),
        sa.Column("description", sa.Text()),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index("ix_occasions_slug", "occasions", ["slug"])

    op.create_table("product_occasions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ornament_id", sa.Integer(), sa.ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("occasion_id", sa.Integer(), sa.ForeignKey("occasions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("relevance_weight", sa.Numeric(4,3), nullable=False, server_default="1.0"),
        sa.Column("assigned_by", sa.Integer(), sa.ForeignKey("admins.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("ornament_id", "occasion_id", name="uq_product_occasions_pair"),
    )
    op.create_index("ix_product_occasions_occasion_ornament", "product_occasions", ["occasion_id", "ornament_id"])

    op.create_table("recommendation_configs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slot_key", sa.String(100), nullable=False, unique=True),
        sa.Column("selection_mode", sa.String(16), nullable=False, server_default="hybrid"),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("max_products", sa.Integer(), nullable=False, server_default="8"),
        sa.Column("min_score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("updated_by", sa.Integer(), sa.ForeignKey("admins.id", ondelete="SET NULL")),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("selection_mode IN ('automatic','manual','hybrid')", name="ck_recommendation_configs_mode"),
        sa.CheckConstraint("max_products BETWEEN 1 AND 30", name="ck_recommendation_configs_limit"),
    )
    op.create_index("ix_recommendation_configs_slot_key", "recommendation_configs", ["slot_key"])

    op.create_table("recommendation_overrides",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slot_key", sa.String(100), nullable=False),
        sa.Column("ornament_id", sa.Integer(), sa.ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("action", sa.String(12), nullable=False),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("starts_at", sa.DateTime()),
        sa.Column("ends_at", sa.DateTime()),
        sa.Column("created_by", sa.Integer(), sa.ForeignKey("admins.id", ondelete="SET NULL")),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("action IN ('pin','exclude')", name="ck_recommendation_overrides_action"),
        sa.UniqueConstraint("slot_key", "ornament_id", name="uq_recommendation_override_slot_product"),
    )
    op.create_index("ix_recommendation_overrides_slot_key", "recommendation_overrides", ["slot_key"])

    op.create_table("recommendation_scores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("ornament_id", sa.Integer(), sa.ForeignKey("ornaments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("slot_key", sa.String(100), nullable=False),
        sa.Column("score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("view_score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("wishlist_score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("enquiry_score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("purchase_score", sa.Numeric(12,4), nullable=False, server_default="0"),
        sa.Column("calculated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("ornament_id", "slot_key", name="uq_recommendation_score_product_slot"),
    )
    op.create_index("ix_recommendation_scores_slot_score", "recommendation_scores", ["slot_key", "score"])

    op.bulk_insert(
        sa.table("occasions", sa.column("name", sa.String), sa.column("slug", sa.String),
                 sa.column("description", sa.Text), sa.column("is_active", sa.Boolean),
                 sa.column("display_order", sa.Integer)),
        [
            {"name": "Wedding", "slug": "wedding", "description": "Jewellery for wedding celebrations", "is_active": True, "display_order": 1},
            {"name": "Engagement", "slug": "engagement", "description": "Pieces for engagements and proposals", "is_active": True, "display_order": 2},
            {"name": "Festival", "slug": "festival", "description": "Festive and celebration wear", "is_active": True, "display_order": 3},
            {"name": "Anniversary", "slug": "anniversary", "description": "Thoughtful anniversary gifts", "is_active": True, "display_order": 4},
            {"name": "Birthday", "slug": "birthday", "description": "Jewellery gifts for birthdays", "is_active": True, "display_order": 5},
            {"name": "Daily Wear", "slug": "daily-wear", "description": "Comfortable everyday designs", "is_active": True, "display_order": 6},
        ],
    )
    # These tables are used only by the FastAPI backend's database connection.
    # No anon/authenticated grants or public policies are created.
    for table in ("product_events", "occasions", "product_occasions",
                  "recommendation_configs", "recommendation_overrides", "recommendation_scores"):
        op.execute(sa.text(f'ALTER TABLE "{table}" ENABLE ROW LEVEL SECURITY'))

def downgrade():
    for table in ("recommendation_scores", "recommendation_overrides", "recommendation_configs",
                  "product_occasions", "occasions", "product_events"):
        op.drop_table(table)
