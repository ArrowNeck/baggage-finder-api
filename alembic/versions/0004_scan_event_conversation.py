"""Link scan events to the finder <-> owner conversation

Revision ID: 0004
Revises: 0003
Create Date: 2026-11-12 00:00:00.000000

A "found" report may start a chat, and the owner's scan-event list exposes the
conversation so the UI can jump straight into it.
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004"
down_revision: str | Sequence[str] | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("baggage_scan_events") as batch_op:
        batch_op.add_column(sa.Column("conversation_id", sa.Uuid(), nullable=True))
        batch_op.create_foreign_key(
            "fk_scan_events_conversation_id",
            "baggage_conversations",
            ["conversation_id"],
            ["id"],
            ondelete="SET NULL",
        )
    op.create_index(
        "ix_baggage_scan_events_conversation_id",
        "baggage_scan_events",
        ["conversation_id"],
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_baggage_scan_events_conversation_id", table_name="baggage_scan_events")
    with op.batch_alter_table("baggage_scan_events") as batch_op:
        batch_op.drop_constraint("fk_scan_events_conversation_id", type_="foreignkey")
        batch_op.drop_column("conversation_id")
