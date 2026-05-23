"""add product sales

Revision ID: f8c4d9b712a1
Revises: e1b6d82a4f3d
Create Date: 2026-05-23 13:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f8c4d9b712a1"
down_revision: Union[str, Sequence[str], None] = "e1b6d82a4f3d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("products", sa.Column("sold_quantity", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("product_sizes", sa.Column("sold_quantity", sa.Integer(), nullable=False, server_default="0"))

    op.create_table(
        "product_sales",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("product_id", sa.String(length=36), nullable=False),
        sa.Column("size_id", sa.String(length=36), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("total_price", sa.Numeric(10, 2), nullable=False),
        sa.Column("created_by", sa.String(length=36), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["size_id"], ["sizes.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("product_sales")

    with op.batch_alter_table("product_sizes") as batch_op:
        batch_op.drop_column("sold_quantity")

    with op.batch_alter_table("products") as batch_op:
        batch_op.drop_column("sold_quantity")
