from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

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
