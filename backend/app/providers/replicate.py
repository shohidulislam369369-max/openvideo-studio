"""Replicate adapter using its standard Predictions REST API.

The selected model must accept the configured input field names. Model inputs differ;
operators should verify them against the model's current Replicate schema.
"""
import httpx
from .base import VideoProvider, ProviderResult
from ..schemas import JobCreate
from ..config import settings

class ReplicateProvider(VideoProvider):
    name = "replicate"
    label = "Replicate (bring your API token)"

    def is_configured(self) -> bool:
        return bool(settings.replicate_api_token and settings.replicate_model_version)

    async def submit(self, request: JobCreate) -> ProviderResult:
        if not self.is_configured():
            return ProviderResult("failed", "Set REPLICATE_API_TOKEN and REPLICATE_MODEL_VERSION on the backend.")
        payload = {
            "version": settings.replicate_model_version,
            "input": {
                settings.replicate_prompt_field: f"{request.prompt}. Visual style: {request.style}.",
                settings.replicate_aspect_field: request.aspect_ratio,
                settings.replicate_duration_field: request.duration_seconds,
            },
        }
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                "https://api.replicate.com/v1/predictions",
                headers={"Authorization": f"Bearer {settings.replicate_api_token}", "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        return ProviderResult("starting", "Replicate prediction accepted; waiting for generation.", data.get("urls", {}).get("get"))

    async def poll(self, status_url: str) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(status_url, headers={"Authorization": f"Bearer {settings.replicate_api_token}"})
            response.raise_for_status()
            return response.json()
