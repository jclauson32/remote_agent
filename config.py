import os
from dataclasses import dataclass
from typing import Optional

@dataclass
class Config:
    odoo_version: str
    github_token: str
    gemini_api_key: str
    github_repo_url: str
    prompt: str
    postgres_password: str = "odoo"
    postgres_user: str = "odoo"
    postgres_db: str = "odoo"
    workdir: str = "/workspace"
    
    @classmethod
    def from_env(cls) -> 'Config':
        return cls(
            odoo_version=os.getenv('ODOO_VERSION', '18.0'),
            github_token=os.getenv('GITHUB_TOKEN', ''),
            gemini_api_key=os.getenv('GEMINI_API_KEY', ''),
            github_repo_url=os.getenv('GITHUB_REPO_URL', ''),
            prompt=os.getenv('PROMPT', ''),
        )
    
    def validate(self) -> None:
        if not self.github_token:
            raise ValueError("GITHUB_TOKEN is required")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY is required")
        if not self.github_repo_url:
            raise ValueError("GITHUB_REPO_URL is required")
        if not self.prompt:
            raise ValueError("PROMPT is required")
