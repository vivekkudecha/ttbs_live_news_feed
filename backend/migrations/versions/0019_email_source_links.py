"""email delivery policy: include source links in digests (on by default)

Off: digests carry no links at all, sources are listed by name. Some mail filters junk link-heavy email
(Microsoft 365 held run #11's digest: 56 outside links plus an "attention" subject).

Revision ID: 0019
Revises: 0018
Create Date: 2026-11-26 16:00:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '0019'
down_revision: str | None = '0018'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column('email_config', sa.Column('include_source_links', sa.Boolean(), nullable=False, server_default=sa.true()))


def downgrade() -> None:
    op.drop_column('email_config', 'include_source_links')
