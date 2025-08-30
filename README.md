# Vinted AutoPost

A FastAPI web application for generating Vinted post descriptions using AI. Upload product images, provide a brief description, and let AI generate compelling Vinted marketplace descriptions.

## Features

- **Multiple Image Upload**: Drag and drop or click to upload up to 10 product images
- **AI-Powered Descriptions**: Generate Vinted-optimized descriptions using OpenAI GPT-4 Vision or Anthropic Claude
- **Multiple AI Providers**: Support for both OpenAI and Anthropic APIs
- **Custom Prompts**: Add specific instructions for AI generation
- **Post Management**: View, edit, and delete your created posts
- **Modern UI**: Clean, responsive interface built with Tailwind CSS

## Tech Stack

- **Backend**: FastAPI with SQLAlchemy and SQLModel
- **Database**: PostgreSQL with async support
- **AI Integration**: OpenAI GPT-4 Vision and Anthropic Claude
- **Frontend**: HTML templates with Tailwind CSS and HTMX
- **File Upload**: Multi-part form uploads with validation
- **Authentication**: JWT-based authentication (from boilerplate)

## Prerequisites

- Python 3.11+
- PostgreSQL database
- Redis (optional, for caching)
- OpenAI API key and/or Anthropic API key

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository-url>
cd vinted-autopost
```

### 2. Install Dependencies

```bash
# Install uv if you haven't already
pip install uv

# Install project dependencies
uv sync
```

### 3. Environment Configuration

Copy the example environment file and configure your settings:

```bash
cp .env.example .env
```

Edit `.env` and update the following:

```env
# Database
POSTGRES_USER=your_db_user
POSTGRES_PASSWORD=your_db_password
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_DB=vinted_autopost

# AI Providers (at least one required)
OPENAI_API_KEY=your-openai-api-key
ANTHROPIC_API_KEY=your-anthropic-api-key

# Security
SECRET_KEY=your-secret-key-here
```

### 4. Database Setup

Create the PostgreSQL database:

```bash
createdb vinted_autopost
```

### 5. Run Migrations

```bash
uv run alembic upgrade head
```

### 6. Start the Application

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at `http://localhost:8000`

## Usage

### Creating a Vinted Post

1. Navigate to the main page (`/`)
2. Enter a brief description of your item
3. Upload product images (drag & drop or click to select)
4. Click "Create Post"
5. Select an AI provider (OpenAI or Anthropic)
6. Optionally add custom instructions
7. Click "Generate Description"
8. Copy the generated description to use on Vinted

### Managing Posts

- View all your posts at `/posts`
- Click "View" to see post details
- Click "Delete" to remove posts
- Generate new AI descriptions for existing posts

## API Endpoints

### Vinted Posts

- `POST /api/v1/vinted-posts/` - Create a new post with images
- `GET /api/v1/vinted-posts/` - List all posts for current user
- `GET /api/v1/vinted-posts/{id}` - Get specific post details
- `PATCH /api/v1/vinted-posts/{id}` - Update a post
- `DELETE /api/v1/vinted-posts/{id}` - Delete a post
- `POST /api/v1/vinted-posts/{id}/generate` - Generate AI description
- `GET /api/v1/vinted-posts/providers` - Get available AI providers

### Authentication

The application includes JWT-based authentication from the FastAPI boilerplate:

- `POST /api/v1/login` - User login
- `POST /api/v1/logout` - User logout
- `POST /api/v1/users/` - Create user account

## AI Configuration

### OpenAI

- **Model**: `gpt-4-vision-preview` (default)
- **Max Tokens**: 1000 (configurable)
- **Temperature**: 0.7 (configurable)

### Anthropic

- **Model**: `claude-3-sonnet-20240229` (default)
- **Max Tokens**: 1000 (configurable)
- **Temperature**: 0.7 (configurable)

## File Upload

- **Supported Formats**: JPEG, PNG, WEBP
- **Max File Size**: 10MB per image
- **Max Images**: 10 per post
- **Storage**: Local filesystem (configurable path)

## Development

### Project Structure

```
vinted-autopost/
├── app/
│   ├── api/v1/           # API routes
│   ├── core/             # Core configuration and services
│   ├── crud/             # Database operations
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── templates/        # HTML templates
│   └── web.py           # Web routes
├── migrations/           # Database migrations
├── uploads/             # Uploaded images
└── pyproject.toml       # Project configuration
```

### Running Tests

```bash
uv run pytest
```

### Code Formatting

```bash
uv run ruff check --fix
```

## Docker Deployment

The project includes Docker configuration:

```bash
# Build and run with Docker Compose
docker-compose up --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions, please open an issue on the repository.
