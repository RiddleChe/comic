"""add visitor_id to visits, index on bookings, check constraints

Revision ID: 0002
Revises: 0001
Create Date: 2026-05-02 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # visits.visitor_id — visits table is empty at migration time, so NOT NULL is safe immediately
    op.add_column(
        "visits",
        sa.Column("visitor_id", postgresql.UUID(as_uuid=True), nullable=False),
    )
    op.create_foreign_key(
        "fk_visits_visitor_id",
        "visits",
        "visitors",
        ["visitor_id"],
        ["id"],
    )

    # index for zone sharing query performance (section 9.1)
    op.create_index(
        "idx_bookings_zone_time",
        "bookings",
        ["zone_id", "start_time"],
    )

    # CHECK constraints on status columns and tariff_type
    op.create_check_constraint(
        "ck_bookings_status",
        "bookings",
        "status IN ('pending', 'confirmed', 'cancelled', 'completed', 'no_show')",
    )
    op.create_check_constraint(
        "ck_visits_status",
        "visits",
        "status IN ('in_progress', 'completed', 'cancelled')",
    )
    op.create_check_constraint(
        "ck_visits_tariff_type",
        "visits",
        "tariff_type IS NULL OR tariff_type IN ('standard', 'group')",
    )


def downgrade() -> None:
    op.drop_constraint("ck_visits_tariff_type", "visits", type_="check")
    op.drop_constraint("ck_visits_status", "visits", type_="check")
    op.drop_constraint("ck_bookings_status", "bookings", type_="check")
    op.drop_index("idx_bookings_zone_time", table_name="bookings")
    op.drop_constraint("fk_visits_visitor_id", "visits", type_="foreignkey")
    op.drop_column("visits", "visitor_id")
