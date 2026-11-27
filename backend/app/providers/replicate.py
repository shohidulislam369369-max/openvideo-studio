"""Replicate adapter for the Minimax Video-01 model endpoint."""
import httpx
from .base import VideoProvider, ProviderResult
from ..schemas import JobCreate
from ..config import settings


class ReplicateProvider(VideoProvider):
    name = "replicate"
    label = "Replicate · Minimax Video-01"

    MODEL_ENDPOINT = "https://api.replicate.com/v1/models/minimax/video-01/predictions"

    def is_configured(self) -> bool:
        return bool(settings.replicate_api_token)

    async def submit(self, request: JobCreate) -> ProviderResult:
        if not self.is_configured():
            return ProviderResult(
                "failed",
                "Replicate is not configured. Set REPLICATE_API_TOKEN on the backend.",
            )

        prompt = f"{request.prompt}. Visual direction: {request.style}."
        payload = {
            "input": {
                "prompt": prompt,
                "prompt_optimizer": True,
            }
        }

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                self.MODEL_ENDPOINT,
                headers={
                    "Authorization": f"Token {settings.replicate_api_token}",
                    "Content-Type": "application/json",
                },
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        status_url = (data.get("urls") or {}).get("get")
        if not status_url:
            raise RuntimeError("Replicate did not return a prediction status URL.")

        return ProviderResult(
            "starting",
            "Minimax Video-01 accepted the request. Generation is processing.",
            status_url,
        )

    async def poll(self, status_url: str) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                status_url,
                headers={"Authorization": f"Token {settings.replicate_api_token}"},
            )
            response.raise_for_status()
            return response.json()
