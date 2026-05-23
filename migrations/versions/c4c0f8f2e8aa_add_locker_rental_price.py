"""add locker rental price

Revision ID: c4c0f8f2e8aa
Revises: 9c2f7a80b713
Create Date: 2026-05-23 11:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4c0f8f2e8aa"
down_revision: Union[str, Sequence[str], None] = "9c2f7a80b713"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("armarios", sa.Column("rental_price", sa.Numeric(10, 2), nullable=True))
    op.add_column("armario_rents", sa.Column("rental_price", sa.Numeric(10, 2), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("armario_rents") as batch_op:
        batch_op.drop_column("rental_price")

    with op.batch_alter_table("armarios") as batch_op:
        batch_op.drop_column("rental_price")
