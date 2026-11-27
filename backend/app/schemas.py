from typing import Literal
from pydantic import BaseModel, Field

class JobCreate(BaseModel):
    prompt: str = Field(min_length=8, max_length=4000)
    provider: str = "demo"
    aspect_ratio: Literal["16:9", "9:16", "1:1"] = "16:9"
    duration_seconds: int = Field(default=8, ge=3, le=120)
    style: str = Field(default="cinematic", max_length=80)

class JobResponse(BaseModel):
    id: str
    status: str
    provider: str
    message: str
    output_url: str | None = None

class SceneCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    prompt: str = Field(min_length=8, max_length=4000)
    duration_seconds: int = Field(default=5, ge=1, le=30)
    order: int = Field(default=0, ge=0)

class SceneResponse(SceneCreate):
    id: str
    project_id: str

class RenderRequest(BaseModel):
    clips: list[str] = Field(min_length=1, max_length=30)
    output_name: str = Field(default="final-video.mp4", max_length=100)
