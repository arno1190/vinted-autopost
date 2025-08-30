import uuid as uuid_pkg
from datetime import UTC, datetime
from typing import List

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.db.database import Base


class VintedPost(Base):
    __tablename__ = "vinted_post"

    id: Mapped[int] = mapped_column("id", autoincrement=True, nullable=False, unique=True, primary_key=True, init=False)
    created_by_user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), index=True)

    # User input
    short_description: Mapped[str] = mapped_column(Text, nullable=False)

    # AI generated content
    ai_generated_description: Mapped[str | None] = mapped_column(Text, default=None)
    ai_provider: Mapped[str | None] = mapped_column(String(50), default=None)  # openai, anthropic, etc.
    ai_prompt_used: Mapped[str | None] = mapped_column(Text, default=None)
    ai_response_metadata: Mapped[dict | None] = mapped_column(JSON, default=None)

    # Status
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft, generated, published

    # Metadata
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(default_factory=uuid_pkg.uuid4, primary_key=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False, index=True)

    # Relationships
    images: Mapped[List["VintedPostImage"]] = relationship(
        "VintedPostImage", back_populates="vinted_post", cascade="all, delete-orphan", default_factory=list
    )


class VintedPostImage(Base):
    __tablename__ = "vinted_post_image"

    id: Mapped[int] = mapped_column("id", autoincrement=True, nullable=False, unique=True, primary_key=True, init=False)
    vinted_post_id: Mapped[int] = mapped_column(ForeignKey("vinted_post.id"), index=True)

    # Image data
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)

    # Order for multiple images
    display_order: Mapped[int] = mapped_column(default=0)

    # Metadata
    uuid: Mapped[uuid_pkg.UUID] = mapped_column(default_factory=uuid_pkg.uuid4, primary_key=True, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default_factory=lambda: datetime.now(UTC))

    # Relationships
    vinted_post: Mapped["VintedPost"] = relationship("VintedPost", back_populates="images", default=None)
