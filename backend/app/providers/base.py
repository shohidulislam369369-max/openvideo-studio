from abc import ABC, abstractmethod
from dataclasses import dataclass
from ..schemas import JobCreate

@dataclass
class ProviderResult:
    status: str
    message: str
    output_url: str | None = None

class VideoProvider(ABC):
    name: str
    label: str

    @abstractmethod
    def is_configured(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    async def submit(self, request: JobCreate) -> ProviderResult:
        raise NotImplementedError
