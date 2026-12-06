"""Stage 7 (ADR-0091): the administrator screen reads the ingestion runs on the app login."""

from pathlib import Path

from alembic import op

revision = "0022_admin_ingestion_read"
down_revision = "0021_accounts_quotas"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(Path(__file__).with_suffix(".sql").read_text())


def downgrade() -> None:
    op.execute(
        "REVOKE SELECT ON app.ingestion_run, app.ingestion_chunk, app.ingestion_event,"
        " app.ingestion_input FROM floatchat_app"
    )
