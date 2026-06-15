import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):

    google_api_key: str = Field(..., env="GOOGLE_API_KEY")
    gemini_model: str = Field(default="gemini-2.5-flash", env="GEMINI_MODEL")

    platform: str = Field(default="gitlab", env="PLATFORM")  # "gitlab" or "github"

    gitlab_token: Optional[str] = Field(default=None, env="GITLAB_TOKEN")
    gitlab_url: str = Field(default="https://gitlab.com", env="GITLAB_URL")
    gitlab_webhook_secret: Optional[str] = Field(default=None, env="GITLAB_WEBHOOK_SECRET")

    agent_name: str = Field(default="MR-Reviewer-Bot", env="AGENT_NAME")
    max_files_to_review: int = Field(default=10, env="MAX_FILES_TO_REVIEW")
    max_diff_lines: int = Field(default=500, env="MAX_DIFF_LINES")

    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")

    class Config:
        env_file = ".env"

        case_sensitive = False

settings = Settings()