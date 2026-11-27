from .base import VideoProvider, ProviderResult
from ..schemas import JobCreate

class DemoProvider(VideoProvider):
    name = "demo"
    label = "Demo (workflow test only)"

    def is_configured(self) -> bool:
        return True

    async def submit(self, request: JobCreate) -> ProviderResult:
        return ProviderResult(
            status="queued",
            message=(
                "Demo job accepted. No video was generated. Connect a real provider "
                "adapter to produce footage."
            ),
        )
