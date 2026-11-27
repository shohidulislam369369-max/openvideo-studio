from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "OpenVideo Studio"
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"
    # Free/open-source ComfyUI runtime. No paid provider is enabled by default.
    comfyui_base_url: str = ""
    comfyui_workflow_json: str = ""
    comfyui_prompt_node_id: str = "6"
    comfyui_prompt_input: str = "text"
    media_dir: str = "./media"
    ffmpeg_binary: str = "ffmpeg"
    max_upload_mb: int = 100
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
