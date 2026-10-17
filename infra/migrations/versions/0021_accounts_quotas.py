"""Stage 7: accounts, audit events, daily usage, ledger accounts, trace context (ADR-0087)."""

from pathlib import Path

from alembic import op

revision = "0021_accounts_quotas"
down_revision = "0020_forecasts"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(Path(__file__).with_suffix(".sql").read_text())


def downgrade() -> None:
    raise RuntimeError("Downgrade refused: accounts and audit events are retained")
