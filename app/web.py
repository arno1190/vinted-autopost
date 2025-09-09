from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# Create templates directory if it doesn't exist
templates_dir = Path(__file__).parent / "templates"
templates_dir.mkdir(exist_ok=True)

templates = Jinja2Templates(directory=str(templates_dir))

router = APIRouter(tags=["web"])


@router.get("/", response_class=HTMLResponse)
async def create_post_page(request: Request):
    """Main page for creating Vinted posts"""
    return templates.TemplateResponse("create_post.html", {"request": request})


@router.get("/posts", response_class=HTMLResponse)
async def posts_list_page(request: Request):
    """Page to view all Vinted posts"""
    return templates.TemplateResponse("posts_list.html", {"request": request})


@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    """Admin dashboard page"""
    return templates.TemplateResponse("admin.html", {"request": request})


@router.get("/api/posts")
async def get_posts_web():
    """Get posts for web interface (no authentication required)"""
    # For now, return empty list since we don't have any posts yet
    # In a real implementation, you'd fetch from database
    return []


@router.get("/api/posts/{post_id}")
async def get_post_web(post_id: int):
    """Get a specific post for web interface (no authentication required)"""
    # For now, return a placeholder
    # In a real implementation, you'd fetch from database
    return {"error": "Post not found"}


@router.delete("/api/posts/{post_id}")
async def delete_post_web(post_id: int):
    """Delete a post for web interface (no authentication required)"""
    # For now, return success
    # In a real implementation, you'd delete from database
    return {"message": "Post deleted successfully"}
