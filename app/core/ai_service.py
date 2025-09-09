import base64
import logging
import os
from pathlib import Path
from typing import Any, Optional

import httpx
from pydantic import BaseModel

from .config import settings

logger = logging.getLogger(__name__)


class AIProviderConfig(BaseModel):
    provider: str
    api_key: str
    model: str
    max_tokens: int = 1000
    temperature: float = 0.7


class AIService:
    def __init__(self):
        self.configs: dict[str, AIProviderConfig] = {}
        self._setup_providers()

    def _setup_providers(self):
        """Setup AI providers from environment variables"""
        if settings.OPENAI_API_KEY:
            self.configs["openai"] = AIProviderConfig(
                provider="openai",
                api_key=settings.OPENAI_API_KEY,
                model=settings.OPENAI_MODEL or "gpt-4-vision-preview",
                max_tokens=settings.OPENAI_MAX_TOKENS or 1000,
                temperature=settings.OPENAI_TEMPERATURE or 0.7,
            )

        if settings.ANTHROPIC_API_KEY:
            self.configs["anthropic"] = AIProviderConfig(
                provider="anthropic",
                api_key=settings.ANTHROPIC_API_KEY,
                model=settings.ANTHROPIC_MODEL or "claude-3-sonnet-20240229",
                max_tokens=settings.ANTHROPIC_MAX_TOKENS or 1000,
                temperature=settings.ANTHROPIC_TEMPERATURE or 0.7,
            )

        if settings.GOOGLE_AI_API_KEY:
            self.configs["google"] = AIProviderConfig(
                provider="google",
                api_key=settings.GOOGLE_AI_API_KEY,
                model=settings.GOOGLE_AI_MODEL or "gemini-1.5-pro",
                max_tokens=settings.GOOGLE_AI_MAX_TOKENS or 1000,
                temperature=settings.GOOGLE_AI_TEMPERATURE or 0.7,
            )

    def _encode_image_to_base64(self, image_path: str) -> str:
        """Encode image to base64 string"""
        # Convert relative path to absolute path
        if not os.path.isabs(image_path):
            # Get the project root directory (assuming this file is in app/core/)
            project_root = Path(__file__).parent.parent.parent
            image_path = project_root / image_path

        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode("utf-8")

    def _create_openai_prompt(self, short_description: str, custom_prompt: Optional[str] = None) -> str:
        """Create prompt for OpenAI"""
        base_prompt = f"""
Tu es un expert en création de descriptions d'annonces Vinted en français.

Description brève de l'utilisateur : "{short_description}"

Basé sur les images fournies, crée une description courte et attractive pour Vinted qui inclut :
- Nom du produit et catégorie
- Description concise de l'état, du matériau et des caractéristiques principales
- Informations de taille si visibles
- Informations de marque si visibles
- Points de vente uniques
- Ton professionnel et amical

IMPORTANT :
- Écris EN FRANÇAIS uniquement
- Garde la description entre 50-150 mots maximum
- Inclus 3-5 hashtags pertinents à la fin (ex: #Zara #RobeÉté #TailleM)
- Sois précis sur l'état de l'article
- Mentionne que le prix est négociable

Format de réponse souhaité :
[Description courte en français]

#hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5
"""

        if custom_prompt:
            base_prompt += f"\n\nInstructions supplémentaires : {custom_prompt}"

        return base_prompt

    def _create_anthropic_prompt(self, short_description: str, custom_prompt: Optional[str] = None) -> str:
        """Create prompt for Anthropic Claude"""
        base_prompt = f"""
Tu es un expert en création de descriptions d'annonces Vinted en français.

Description brève de l'utilisateur : "{short_description}"

Basé sur les images fournies, crée une description courte et attractive pour Vinted qui inclut :
- Nom du produit et catégorie
- Description concise de l'état, du matériau et des caractéristiques principales
- Informations de taille si visibles
- Informations de marque si visibles
- Points de vente uniques
- Ton professionnel et amical

IMPORTANT :
- Écris EN FRANÇAIS uniquement
- Garde la description entre 50-150 mots maximum
- Inclus 3-5 hashtags pertinents à la fin (ex: #Zara #RobeÉté #TailleM)
- Sois précis sur l'état de l'article
- Mentionne que le prix est négociable

Format de réponse souhaité :
[Description courte en français]

#hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5
"""

        if custom_prompt:
            base_prompt += f"\n\nInstructions supplémentaires : {custom_prompt}"

        return base_prompt

    def _create_google_prompt(self, short_description: str, custom_prompt: Optional[str] = None) -> str:
        """Create prompt for Google Gemini"""
        base_prompt = f"""
Tu es un expert en création de descriptions d'annonces Vinted en français.

Description brève de l'utilisateur : "{short_description}"

Basé sur les images fournies, crée une description courte et attractive pour Vinted qui inclut :
- Nom du produit et catégorie
- Description concise de l'état, du matériau et des caractéristiques principales
- Informations de taille si visibles
- Informations de marque si visibles
- Points de vente uniques
- Ton professionnel et amical

IMPORTANT :
- Écris EN FRANÇAIS uniquement
- Garde la description entre 50-150 mots maximum
- Inclus 3-5 hashtags pertinents à la fin (ex: #Zara #RobeÉté #TailleM)
- Sois précis sur l'état de l'article
- Mentionne que le prix est négociable

Format de réponse souhaité :
[Description courte en français]

#hashtag1 #hashtag2 #hashtag3 #hashtag4 #hashtag5
"""

        if custom_prompt:
            base_prompt += f"\n\nInstructions supplémentaires : {custom_prompt}"

        return base_prompt

    async def generate_description_openai(
        self, image_paths: list[str], short_description: str, custom_prompt: Optional[str] = None
    ) -> dict[str, Any]:
        """Generate description using OpenAI GPT-4 Vision"""
        config = self.configs.get("openai")
        if not config:
            raise ValueError("OpenAI not configured")

        # Encode images to base64
        encoded_images = []
        for image_path in image_paths:
            if Path(image_path).exists():
                encoded_images.append(
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{self._encode_image_to_base64(image_path)}"},
                    }
                )

        # Prepare messages
        messages = [
            {
                "role": "user",
                "content": [{"type": "text", "text": self._create_openai_prompt(short_description, custom_prompt)}]
                + encoded_images,
            }
        ]

        # Make API request
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {config.api_key}", "Content-Type": "application/json"},
                json={
                    "model": config.model,
                    "messages": messages,
                    "max_tokens": config.max_tokens,
                    "temperature": config.temperature,
                },
                timeout=60.0,
            )

            if response.status_code != 200:
                raise Exception(f"OpenAI API error: {response.status_code} - {response.text}")

            result = response.json()
            return {
                "provider": "openai",
                "model": config.model,
                "description": result["choices"][0]["message"]["content"],
                "usage": result.get("usage", {}),
                "response_id": result.get("id"),
            }

    async def generate_description_anthropic(
        self, image_paths: list[str], short_description: str, custom_prompt: Optional[str] = None
    ) -> dict[str, Any]:
        """Generate description using Anthropic Claude"""
        config = self.configs.get("anthropic")
        if not config:
            raise ValueError("Anthropic not configured")

        # Encode images to base64
        encoded_images = []
        for image_path in image_paths:
            if Path(image_path).exists():
                with open(image_path, "rb") as image_file:
                    image_data = base64.b64encode(image_file.read()).decode("utf-8")
                    encoded_images.append(
                        {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": image_data}}
                    )

        # Prepare content
        content = [
            {"type": "text", "text": self._create_anthropic_prompt(short_description, custom_prompt)}
        ] + encoded_images

        # Make API request
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": config.api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json={
                    "model": config.model,
                    "max_tokens": config.max_tokens,
                    "temperature": config.temperature,
                    "messages": [{"role": "user", "content": content}],
                },
                timeout=60.0,
            )

            if response.status_code != 200:
                raise Exception(f"Anthropic API error: {response.status_code} - {response.text}")

            result = response.json()
            return {
                "provider": "anthropic",
                "model": config.model,
                "description": result["content"][0]["text"],
                "usage": result.get("usage", {}),
                "response_id": result.get("id"),
            }

    async def generate_description_google(
        self, image_paths: list[str], short_description: str, custom_prompt: Optional[str] = None
    ) -> dict[str, Any]:
        """Generate description using Google Gemini"""
        config = self.configs.get("google")
        if not config:
            raise ValueError("Google AI not configured")

        # Encode images to base64
        encoded_images = []
        for image_path in image_paths:
            if Path(image_path).exists():
                encoded_images.append(
                    {"inline_data": {"mime_type": "image/jpeg", "data": self._encode_image_to_base64(image_path)}}
                )

        # Prepare content
        content = [{"text": self._create_google_prompt(short_description, custom_prompt)}] + encoded_images

        # Make API request
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{config.model}:generateContent?key={config.api_key}",
                json={
                    "contents": [{"parts": content}],
                    "generationConfig": {
                        "temperature": config.temperature,
                        "maxOutputTokens": config.max_tokens,
                    },
                },
                timeout=60.0,
            )

            if response.status_code != 200:
                raise Exception(f"Google AI API error: {response.status_code} - {response.text}")

            result = response.json()
            return {
                "provider": "google",
                "model": config.model,
                "description": result["candidates"][0]["content"]["parts"][0]["text"],
                "usage": result.get("usageMetadata", {}),
                "response_id": result.get("candidates", [{}])[0].get("finishReason"),
            }

    async def generate_description(
        self, provider: str, image_paths: list[str], short_description: str, custom_prompt: Optional[str] = None
    ) -> dict[str, Any]:
        """Generate description using specified provider"""
        if provider == "openai":
            return await self.generate_description_openai(image_paths, short_description, custom_prompt)
        elif provider == "anthropic":
            return await self.generate_description_anthropic(image_paths, short_description, custom_prompt)
        elif provider == "google":
            return await self.generate_description_google(image_paths, short_description, custom_prompt)
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    def get_available_providers(self) -> list[str]:
        """Get list of available AI providers"""
        return list(self.configs.keys())


# Global AI service instance
ai_service = AIService()
