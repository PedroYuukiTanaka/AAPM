"""add locker occupant history fields

Revision ID: 9c2f7a80b713
Revises: 15ca0f623b04
Create Date: 2026-05-23 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9c2f7a80b713"
down_revision: Union[str, Sequence[str], None] = "15ca0f623b04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("armarios", sa.Column("occupant_name", sa.String(length=255), nullable=True))
    op.add_column("armario_rents", sa.Column("occupant_name", sa.String(length=255), nullable=True))
    op.add_column("armario_rents", sa.Column("phone", sa.String(length=20), nullable=True))
    op.add_column("armario_rents", sa.Column("room", sa.String(length=100), nullable=True))
    op.add_column("armario_rents", sa.Column("description", sa.String(length=500), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("armario_rents") as batch_op:
        batch_op.drop_column("description")
        batch_op.drop_column("room")
        batch_op.drop_column("phone")
        batch_op.drop_column("occupant_name")

    with op.batch_alter_table("armarios") as batch_op:
        batch_op.drop_column("occupant_name")
