"""add locker student email notifications

Revision ID: e1b6d82a4f3d
Revises: c4c0f8f2e8aa
Create Date: 2026-05-23 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e1b6d82a4f3d"
down_revision: Union[str, Sequence[str], None] = "c4c0f8f2e8aa"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("armarios", sa.Column("occupant_email", sa.String(length=255), nullable=True))
    op.add_column("armario_rents", sa.Column("occupant_email", sa.String(length=255), nullable=True))
    op.add_column("armario_rents", sa.Column("notified_5_days_at", sa.DateTime(), nullable=True))
    op.add_column("armario_rents", sa.Column("notified_1_day_at", sa.DateTime(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("armario_rents") as batch_op:
        batch_op.drop_column("notified_1_day_at")
        batch_op.drop_column("notified_5_days_at")
        batch_op.drop_column("occupant_email")

    with op.batch_alter_table("armarios") as batch_op:
        batch_op.drop_column("occupant_email")
