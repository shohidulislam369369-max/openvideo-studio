from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "OpenVideo Studio"
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"
    replicate_api_token: str = ""
    replicate_model_version: str = ""
    replicate_prompt_field: str = "prompt"
    replicate_aspect_field: str = "aspect_ratio"
    replicate_duration_field: str = "duration"
    media_dir: str = "./media"
    ffmpeg_binary: str = "ffmpeg"
    max_upload_mb: int = 100
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def allowed_origins(self) -> list[str]:
        return [x.strip() for x in self.cors_origins.split(",") if x.strip()]

settings = Settings()
