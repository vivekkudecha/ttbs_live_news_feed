"""data fix: email digests that were only logged, not delivered

When Microsoft Graph was not set up, email fell back to the console adapter, which writes the message
to the worker log, and the digest was still marked "sent" (run #11 on 26 Nov 2026: three PAMs got
nothing). Email now waits in the queue until Graph is set up (adapters.EmailNotConfigured). This marks
the digests that were only logged as failed with a clear reason, so they show as not delivered and can
be resent. Idempotent; Graph deliveries are untouched.

Revision ID: 0018
Revises: 0017
Create Date: 2026-11-26 15:00:00.000000
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = '0018'
down_revision: str | None = '0017'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

REASON = "Not delivered: email was not set up, so this digest was only logged. Resend it."

_md = sa.MetaData()
_n = sa.Table('notifications', _md, sa.Column('id'), sa.Column('channel'), sa.Column('status'), sa.Column('last_error'),
              sa.Column('sent_at'), sa.Column('next_attempt_at'))
_a = sa.Table('notification_attempts', _md, sa.Column('id'), sa.Column('notification_id'), sa.Column('outcome'), sa.Column('adapter'))


def flag(bind) -> list[int]:
    """Mark email digests whose successful attempt went to the console adapter. Returns their ids."""
    latest_sent = (sa.select(_a.c.notification_id, sa.func.max(_a.c.id).label('aid'))
                   .where(_a.c.outcome == 'sent').group_by(_a.c.notification_id).subquery())
    ids = list(bind.execute(
        sa.select(_n.c.id)
        .select_from(_n.join(latest_sent, latest_sent.c.notification_id == _n.c.id).join(_a, _a.c.id == latest_sent.c.aid))
        .where(_n.c.channel == 'email', _n.c.status == 'sent', _a.c.adapter == 'console')
    ).scalars())
    for i in range(0, len(ids), 1000):
        bind.execute(sa.update(_n).where(_n.c.id.in_(ids[i:i + 1000]))
                     .values(status='failed', last_error=REASON, sent_at=None, next_attempt_at=None))
    return ids


def upgrade() -> None:
    flag(op.get_bind())


def downgrade() -> None:
    pass  # a data fix: they were never delivered
