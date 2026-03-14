"""Configuration management for Gem Team"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    openai_api_key: Optional[str] = None
    openai_api_base: Optional[str] = None  # For OpenRouter or custom endpoints
    anthropic_api_key: Optional[str] = None
    
    # Model Configuration
    default_model: str = "openai:gpt-4o-mini"
    orchestrator_model: str = "openai:gpt-4o-mini"
    
    # Paths
    workspace_root: Path = Path.cwd()
    docs_path: Path = Path("docs")
    plans_path: Path = Path("docs/plan")
    
    # Execution Settings
    max_parallel_agents: int = 4
    max_retries: int = 3
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def get_settings() -> Settings:
    """Get application settings"""
    return Settings()
