"""Configuration settings for Work Instructions Web App"""
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # App Info
    app_name: str = "Work Instructions Generator"
    version: str = "2.0.0-web"

    # Server
    host: str = "0.0.0.0"  # Listen on all network interfaces
    port: int = 5000

    # Paths
    base_dir: Path = Path(__file__).parent.parent
    template_path: Path = base_dir / "templates" / "WI_V00_Montare componente CCP alb.xlsx"
    upload_dir: Path = base_dir / "storage" / "uploads"
    drafts_dir: Path = base_dir / "storage" / "drafts"
    generated_dir: Path = base_dir / "storage" / "generated"

    # Session
    secret_key: str = "your-secret-key-change-in-production"  # Change in .env
    session_timeout_hours: int = 24

    # File Upload
    max_upload_size_mb: int = 50
    allowed_image_extensions: set = {".jpg", ".jpeg", ".png", ".bmp"}

    # Autosave
    autosave_interval_seconds: int = 30

    # Multi-user
    max_concurrent_sessions: int = 50
    cleanup_interval_hours: int = 1

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Global settings instance
settings = Settings()

# Ensure storage directories exist
settings.upload_dir.mkdir(parents=True, exist_ok=True)
settings.drafts_dir.mkdir(parents=True, exist_ok=True)
settings.generated_dir.mkdir(parents=True, exist_ok=True)
