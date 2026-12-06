"""Stage 7 (ADR-0090): the ingestion pool records a run's trace context through a function."""

from pathlib import Path

from alembic import op

revision = "0023_run_trace_writer"
down_revision = "0022_admin_ingestion_read"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(Path(__file__).with_suffix(".sql").read_text())


def downgrade() -> None:
    op.execute("DROP FUNCTION app.set_run_trace(uuid, text)")
