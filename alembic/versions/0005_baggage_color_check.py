"""Create the baggage color CHECK that fe366634041e left empty

Revision ID: 0005
Revises: 0004
Create Date: 2026-11-13 00:00:00.000000

The constraint lives in the model but no migration ever created it, and the
original expression (`color ~ ...`) is Postgres-only. This uses primitives that
work on both Postgres and SQLite, so `create_all` in tests and a real migration
enforce the same rule.
"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0005"
down_revision: str | Sequence[str] | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_CONSTRAINT = "ck_baggages_color_hex"
_HEX_DIGITS = "0123456789abcdef"


def _hex_color_sql() -> str:
    digits = ", ".join(repr(digit) for digit in _HEX_DIGITS)
    positions = [f"lower(substr(color, {pos}, 1)) IN ({digits})" for pos in range(2, 8)]
    return "length(color) = 7 AND substr(color, 1, 1) = '#' AND " + " AND ".join(positions)


def upgrade() -> None:
    """Upgrade schema."""
    with op.batch_alter_table("baggages") as batch_op:
        batch_op.create_check_constraint(_CONSTRAINT, _hex_color_sql())


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table("baggages") as batch_op:
        batch_op.drop_constraint(_CONSTRAINT, type_="check")
