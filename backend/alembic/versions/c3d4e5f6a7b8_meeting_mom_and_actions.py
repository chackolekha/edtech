"""Add mentor meeting MoM and student actions.

Revision ID: c3d4e5f6a7b8
Revises: a2493f9992ca
Create Date: 2026-11-30
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c3d4e5f6a7b8"
down_revision: Union[str, None] = "a2493f9992ca"
depends_on: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("mentor_bookings", schema=None) as batch_op:
        batch_op.add_column(sa.Column("minutes_of_meeting", sa.Text(), nullable=True))
        batch_op.add_column(sa.Column("mom_updated_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("mom_updated_by", sa.Uuid(), nullable=True))
        batch_op.create_foreign_key(
            "fk_mentor_bookings_mom_updated_by_users",
            "users",
            ["mom_updated_by"],
            ["id"],
        )

    op.create_table(
        "mentor_actions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("booking_id", sa.Uuid(), nullable=False),
        sa.Column("student_id", sa.Uuid(), nullable=False),
        sa.Column("mentor_id", sa.Uuid(), nullable=False),
        sa.Column("action", sa.String(length=500), nullable=False),
        sa.Column("due_at", sa.DateTime(), nullable=True),
        sa.Column("is_done", sa.Boolean(), nullable=False),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["booking_id"], ["mentor_bookings.id"]),
        sa.ForeignKeyConstraint(["student_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["mentor_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    with op.batch_alter_table("mentor_actions", schema=None) as batch_op:
        batch_op.create_index(batch_op.f("ix_mentor_actions_booking_id"), ["booking_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_mentor_actions_student_id"), ["student_id"], unique=False)
        batch_op.create_index(batch_op.f("ix_mentor_actions_mentor_id"), ["mentor_id"], unique=False)


def downgrade() -> None:
    with op.batch_alter_table("mentor_actions", schema=None) as batch_op:
        batch_op.drop_index(batch_op.f("ix_mentor_actions_mentor_id"))
        batch_op.drop_index(batch_op.f("ix_mentor_actions_student_id"))
        batch_op.drop_index(batch_op.f("ix_mentor_actions_booking_id"))
    op.drop_table("mentor_actions")

    with op.batch_alter_table("mentor_bookings", schema=None) as batch_op:
        batch_op.drop_constraint("fk_mentor_bookings_mom_updated_by_users", type_="foreignkey")
        batch_op.drop_column("mom_updated_by")
        batch_op.drop_column("mom_updated_at")
        batch_op.drop_column("minutes_of_meeting")
