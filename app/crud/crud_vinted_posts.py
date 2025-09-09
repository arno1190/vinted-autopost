from typing import List
from uuid import UUID

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.db.database import async_get_db
from ..models.vinted_post import VintedPost, VintedPostImage
from ..schemas.vinted_post import (
    VintedPostCreate,
    VintedPostImageCreate,
    VintedPostUpdate,
)


class VintedPostCRUD:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, vinted_post_data: VintedPostCreate, user_id: int) -> VintedPost:
        """Create a new Vinted post"""
        vinted_post = VintedPost(
            short_description=vinted_post_data.short_description, created_by_user_id=user_id, status="draft"
        )
        self.session.add(vinted_post)
        await self.session.commit()  # Commit to get the ID
        await self.session.refresh(vinted_post)
        return vinted_post

    async def get_by_id(self, vinted_post_id: int, user_id: int) -> VintedPost | None:
        """Get Vinted post by ID for a specific user"""
        result = await self.session.execute(
            select(VintedPost).where(
                VintedPost.id == vinted_post_id,
                VintedPost.created_by_user_id == user_id,
                VintedPost.is_deleted == False,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_uuid(self, uuid: UUID, user_id: int) -> VintedPost | None:
        """Get Vinted post by UUID for a specific user"""
        result = await self.session.execute(
            select(VintedPost).where(
                VintedPost.uuid == uuid, VintedPost.created_by_user_id == user_id, VintedPost.is_deleted == False
            )
        )
        return result.scalar_one_or_none()

    async def get_all_for_user(self, user_id: int, skip: int = 0, limit: int = 100) -> List[VintedPost]:
        """Get all Vinted posts for a user with pagination"""
        from sqlalchemy.orm import selectinload

        result = await self.session.execute(
            select(VintedPost)
            .options(selectinload(VintedPost.images))
            .where(VintedPost.created_by_user_id == user_id, VintedPost.is_deleted == False)
            .order_by(VintedPost.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def update(self, vinted_post: VintedPost, update_data: VintedPostUpdate) -> VintedPost:
        """Update a Vinted post"""
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(vinted_post, field, value)

        await self.session.commit()
        await self.session.refresh(vinted_post)
        return vinted_post

    async def delete(self, vinted_post: VintedPost) -> bool:
        """Soft delete a Vinted post"""
        vinted_post.is_deleted = True
        await self.session.commit()
        return True

    async def get_with_images(self, vinted_post_id: int, user_id: int) -> VintedPost | None:
        """Get Vinted post with all its images"""
        from sqlalchemy.orm import selectinload

        result = await self.session.execute(
            select(VintedPost)
            .options(selectinload(VintedPost.images))
            .where(
                VintedPost.id == vinted_post_id,
                VintedPost.created_by_user_id == user_id,
                VintedPost.is_deleted == False,
            )
        )
        return result.scalar_one_or_none()


class VintedPostImageCRUD:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, vinted_post_id: int, image_data: VintedPostImageCreate) -> VintedPostImage:
        """Create a new Vinted post image"""
        image = VintedPostImage(
            vinted_post_id=vinted_post_id,
            filename=image_data.filename,
            file_path=image_data.file_path,
            file_size=image_data.file_size,
            mime_type=image_data.mime_type,
            display_order=image_data.display_order,
        )
        self.session.add(image)
        await self.session.commit()  # Commit to save the image
        await self.session.refresh(image)
        return image

    async def get_by_vinted_post_id(self, vinted_post_id: int) -> List[VintedPostImage]:
        """Get all images for a Vinted post"""
        result = await self.session.execute(
            select(VintedPostImage)
            .where(VintedPostImage.vinted_post_id == vinted_post_id)
            .order_by(VintedPostImage.display_order)
        )
        return result.scalars().all()

    async def delete_by_vinted_post_id(self, vinted_post_id: int) -> bool:
        """Delete all images for a Vinted post"""
        result = await self.session.execute(
            select(VintedPostImage).where(VintedPostImage.vinted_post_id == vinted_post_id)
        )
        images = result.scalars().all()
        for image in images:
            await self.session.delete(image)
        await self.session.commit()
        return True


# Dependency functions
async def get_vinted_post_crud(session: AsyncSession = Depends(async_get_db)) -> VintedPostCRUD:
    return VintedPostCRUD(session)


async def get_vinted_post_image_crud(session: AsyncSession = Depends(async_get_db)) -> VintedPostImageCRUD:
    return VintedPostImageCRUD(session)
