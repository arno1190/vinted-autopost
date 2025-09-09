"""Add vinted post models

Revision ID: 001
Revises:
Create Date: 2025-08-30 14:45:00.000000

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "001"
down_revision = "000"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create vinted_post table
    op.create_table(
        "vinted_post",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("created_by_user_id", sa.Integer(), nullable=False),
        sa.Column("short_description", sa.Text(), nullable=False),
        sa.Column("ai_generated_description", sa.Text(), nullable=True),
        sa.Column("ai_provider", sa.String(length=50), nullable=True),
        sa.Column("ai_prompt_used", sa.Text(), nullable=True),
        sa.Column("ai_response_metadata", postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=True),
        sa.Column("uuid", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("is_deleted", sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(
            ["created_by_user_id"],
            ["user.id"],
        ),
        sa.PrimaryKeyConstraint("id", "uuid"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("uuid"),
    )
    op.create_index(op.f("ix_vinted_post_created_by_user_id"), "vinted_post", ["created_by_user_id"], unique=False)
    op.create_index(op.f("ix_vinted_post_is_deleted"), "vinted_post", ["is_deleted"], unique=False)

    # Create vinted_post_image table
    op.create_table(
        "vinted_post_image",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("vinted_post_id", sa.Integer(), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("mime_type", sa.String(length=100), nullable=False),
        sa.Column("display_order", sa.Integer(), nullable=True),
        sa.Column("uuid", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["vinted_post_id"],
            ["vinted_post.id"],
        ),
        sa.PrimaryKeyConstraint("id", "uuid"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("uuid"),
    )
    op.create_index(op.f("ix_vinted_post_image_vinted_post_id"), "vinted_post_image", ["vinted_post_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_vinted_post_image_vinted_post_id"), table_name="vinted_post_image")
    op.drop_table("vinted_post_image")
    op.drop_index(op.f("ix_vinted_post_is_deleted"), table_name="vinted_post")
    op.drop_index(op.f("ix_vinted_post_created_by_user_id"), table_name="vinted_post")
    op.drop_table("vinted_post")
