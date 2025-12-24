"""Configuration and environment variables."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/decision_forensics"
    
    # Vertex AI / Gemini
    gcp_project_id: str
    google_application_credentials: Optional[str] = None
    gcp_location: str = "us-central1"
    gemini_model: str = "gemini-1.5-pro"
    
    # Datadog
    datadog_service_name: str = "decision-forensics"
    datadog_env: str = "development"
    dd_agent_host: Optional[str] = "localhost"
    dd_agent_port: Optional[int] = 8126
    
    # Application
    api_title: str = "AI Decision Forensics API"
    api_version: str = "1.0.0"
    debug: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env that aren't in the model


settings = Settings()

