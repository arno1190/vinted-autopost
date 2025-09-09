import os
import uuid
from pathlib import Path
from typing import Annotated, List

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from ...api.dependencies import get_current_user
from ...core.ai_service import ai_service
from ...core.config import settings
from ...core.db.database import async_get_db
from ...core.exceptions.http_exceptions import NotFoundException
from ...crud.crud_vinted_posts import (
    VintedPostCRUD,
    VintedPostImageCRUD,
    get_vinted_post_crud,
    get_vinted_post_image_crud,
)
from ...schemas.vinted_post import (
    VintedPostGenerateRequest,
    VintedPostGenerateResponse,
    VintedPostListResponse,
    VintedPostResponse,
    VintedPostUpdate,
)

router = APIRouter(prefix="/vinted-posts", tags=["vinted-posts"])


def ensure_upload_directory():
    """Ensure upload directory exists"""
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


async def save_uploaded_file(upload_file: UploadFile, upload_dir: Path) -> tuple[str, int]:
    """Save uploaded file and return file path and size"""
    # Generate unique filename
    file_extension = Path(upload_file.filename).suffix
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = upload_dir / unique_filename

    # Save file
    content = await upload_file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    return str(file_path), len(content)


@router.post("/", response_model=VintedPostResponse, status_code=201)
async def create_vinted_post(
    short_description: Annotated[str, Form()],
    files: Annotated[List[UploadFile], File()],
    current_user: Annotated[dict, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> VintedPostResponse:
    """Create a new Vinted post with uploaded images"""

    # Validate files
    if not files:
        raise HTTPException(status_code=400, detail="At least one image is required")

    if len(files) > 10:  # Limit to 10 images
        raise HTTPException(status_code=400, detail="Maximum 10 images allowed")

    # Validate file types and sizes
    for file in files:
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file.content_type} not allowed. Allowed types: {settings.ALLOWED_IMAGE_TYPES}",
            )

        if file.size and file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is too large. Maximum size: {settings.MAX_FILE_SIZE} bytes",
            )

    # Ensure upload directory exists
    upload_dir = ensure_upload_directory()

    # Use a different approach - create post and get ID using raw SQL
    from sqlalchemy import text

    from ...models.vinted_post import VintedPost

    try:
        # Create Vinted post using raw SQL to ensure we get the ID
        result = await db.execute(
            text("""
                INSERT INTO vinted_post (short_description, created_by_user_id, status, uuid, created_at, is_deleted)
                VALUES (:short_description, :created_by_user_id, :status, gen_random_uuid(), NOW(), false)
                RETURNING id
            """),
            {"short_description": short_description, "created_by_user_id": current_user["id"], "status": "draft"},
        )

        vinted_post_id = result.scalar()
        if not vinted_post_id:
            raise HTTPException(status_code=500, detail="Failed to create post")

        # Save uploaded files
        for i, file in enumerate(files):
            file_path, file_size = await save_uploaded_file(file, upload_dir)

            # Create image using raw SQL
            await db.execute(
                text("""
                    INSERT INTO vinted_post_image (vinted_post_id, filename, file_path, file_size, mime_type, display_order, uuid, created_at)
                    VALUES (:vinted_post_id, :filename, :file_path, :file_size, :mime_type, :display_order, gen_random_uuid(), NOW())
                """),
                {
                    "vinted_post_id": vinted_post_id,
                    "filename": file.filename or f"image_{i}.jpg",
                    "file_path": file_path,
                    "file_size": file_size,
                    "mime_type": file.content_type or "image/jpeg",
                    "display_order": i,
                },
            )

        await db.commit()

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create post: {str(e)}")

    # Get the created post with images
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload

    result = await db.execute(
        select(VintedPost)
        .options(selectinload(VintedPost.images))
        .where(
            VintedPost.id == vinted_post_id,
            VintedPost.created_by_user_id == current_user["id"],
            VintedPost.is_deleted == False,
        )
    )
    created_post = result.scalar_one_or_none()

    if not created_post:
        raise HTTPException(status_code=500, detail="Failed to create post")

    return VintedPostResponse.model_validate(created_post)


@router.get("/", response_model=List[VintedPostListResponse])
async def list_vinted_posts(
    current_user: Annotated[dict, Depends(get_current_user)],
    vinted_post_crud: Annotated[VintedPostCRUD, Depends(get_vinted_post_crud)],
    skip: int = 0,
    limit: int = 100,
) -> List[VintedPostListResponse]:
    """Get all Vinted posts for the current user"""
    posts = await vinted_post_crud.get_all_for_user(current_user["id"], skip, limit)

    result = []
    for post in posts:
        # Count images for this post
        image_count = len(post.images) if hasattr(post, "images") else 0

        post_data = VintedPostListResponse(
            id=post.id,
            uuid=post.uuid,
            short_description=post.short_description,
            ai_generated_description=post.ai_generated_description,
            status=post.status,
            created_at=post.created_at,
            image_count=image_count,
        )
        result.append(post_data)

    return result


@router.get("/providers", response_model=List[str])
async def get_available_ai_providers() -> List[str]:
    """Get list of available AI providers"""
    return ai_service.get_available_providers()


@router.get("/test")
async def test_endpoint() -> dict:
    """Test endpoint to verify authentication"""
    return {"message": "test endpoint works", "available_providers": ai_service.get_available_providers()}


@router.get("/test-no-auth")
async def test_endpoint_no_auth() -> dict:
    """Test endpoint without any authentication"""
    return {"message": "no auth endpoint works", "available_providers": ai_service.get_available_providers()}


@router.get("/{vinted_post_id}", response_model=VintedPostResponse)
async def get_vinted_post(
    vinted_post_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    vinted_post_crud: Annotated[VintedPostCRUD, Depends(get_vinted_post_crud)],
) -> VintedPostResponse:
    """Get a specific Vinted post by ID"""
    post = await vinted_post_crud.get_with_images(vinted_post_id, current_user["id"])
    if not post:
        raise NotFoundException("Vinted post not found")

    return VintedPostResponse.model_validate(post)


@router.patch("/{vinted_post_id}", response_model=VintedPostResponse)
async def update_vinted_post(
    vinted_post_id: int,
    update_data: VintedPostUpdate,
    current_user: Annotated[dict, Depends(get_current_user)],
    vinted_post_crud: Annotated[VintedPostCRUD, Depends(get_vinted_post_crud)],
) -> VintedPostResponse:
    """Update a Vinted post"""
    post = await vinted_post_crud.get_by_id(vinted_post_id, current_user["id"])
    if not post:
        raise NotFoundException("Vinted post not found")

    updated_post = await vinted_post_crud.update(post, update_data)
    return VintedPostResponse.model_validate(updated_post)


@router.delete("/{vinted_post_id}", status_code=204)
async def delete_vinted_post(
    vinted_post_id: int,
    current_user: Annotated[dict, Depends(get_current_user)],
    vinted_post_crud: Annotated[VintedPostCRUD, Depends(get_vinted_post_crud)],
    vinted_post_image_crud: Annotated[VintedPostImageCRUD, Depends(get_vinted_post_image_crud)],
):
    """Delete a Vinted post and its images"""
    post = await vinted_post_crud.get_by_id(vinted_post_id, current_user["id"])
    if not post:
        raise NotFoundException("Vinted post not found")

    # Delete images from filesystem
    images = await vinted_post_image_crud.get_by_vinted_post_id(vinted_post_id)
    for image in images:
        try:
            if os.path.exists(image.file_path):
                os.remove(image.file_path)
        except Exception as e:
            # Log error but continue with deletion
            print(f"Error deleting file {image.file_path}: {e}")

    # Delete images from database
    await vinted_post_image_crud.delete_by_vinted_post_id(vinted_post_id)

    # Delete the post
    await vinted_post_crud.delete(post)


@router.post("/{vinted_post_id}/generate", response_model=VintedPostGenerateResponse)
async def generate_ai_description(
    vinted_post_id: int,
    generate_request: VintedPostGenerateRequest,
    current_user: Annotated[dict, Depends(get_current_user)],
    vinted_post_crud: Annotated[VintedPostCRUD, Depends(get_vinted_post_crud)],
    vinted_post_image_crud: Annotated[VintedPostImageCRUD, Depends(get_vinted_post_image_crud)],
) -> VintedPostGenerateResponse:
    """Generate AI description for a Vinted post"""

    # Get the post
    post = await vinted_post_crud.get_by_id(vinted_post_id, current_user["id"])
    if not post:
        raise NotFoundException("Vinted post not found")

    # Get images for the post
    images = await vinted_post_image_crud.get_by_vinted_post_id(vinted_post_id)
    if not images:
        raise HTTPException(status_code=400, detail="No images found for this post")

    # Check if AI provider is available
    available_providers = ai_service.get_available_providers()
    if generate_request.ai_provider not in available_providers:
        raise HTTPException(
            status_code=400,
            detail=f"AI provider '{generate_request.ai_provider}' not available. Available providers: {available_providers}",
        )

    try:
        # Get image paths
        image_paths = [image.file_path for image in images]

        # Generate description using AI
        ai_result = await ai_service.generate_description(
            provider=generate_request.ai_provider,
            image_paths=image_paths,
            short_description=post.short_description,
            custom_prompt=generate_request.custom_prompt,
        )

        # Update the post with AI-generated content
        update_data = VintedPostUpdate(
            ai_generated_description=ai_result["description"],
            ai_provider=ai_result["provider"],
            ai_prompt_used=ai_result.get("prompt_used"),
            ai_response_metadata=ai_result,
            status="generated",
        )

        updated_post = await vinted_post_crud.update(post, update_data)

        return VintedPostGenerateResponse(
            success=True,
            message="AI description generated successfully",
            generated_description=ai_result["description"],
            ai_provider=ai_result["provider"],
        )

    except Exception as e:
        return VintedPostGenerateResponse(success=False, message=f"Failed to generate AI description: {str(e)}")


# Serve uploaded images
@router.get("/images/{filename}")
async def serve_image(filename: str):
    """Serve uploaded images"""
    upload_dir = Path(settings.UPLOAD_DIR)
    file_path = upload_dir / filename

    if not file_path.exists():
        raise NotFoundException("Image not found")

    # In a production environment, you'd want to serve files through a proper static file server
    # For now, we'll return a simple response
    return {"message": f"Image {filename} would be served here"}
