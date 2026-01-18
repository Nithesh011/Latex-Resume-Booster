"""
Configuration settings for the ATS Resume Optimizer application.
"""

import os
from dataclasses import dataclass
from typing import List

@dataclass
class Config:
    """Application configuration."""
    
    # Flask settings
    SECRET_KEY: str = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')
    DEBUG: bool = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Analysis settings
    MAX_RESUME_LENGTH: int = 50000  # Maximum LaTeX resume length in characters
    MAX_JD_LENGTH: int = 20000      # Maximum job description length in characters
    
    # Supported LaTeX templates (initially limited to 1-2)
    SUPPORTED_LATEX_TEMPLATES: List[str] = [
        'article',  # Basic article class
        'moderncv'  # Popular resume template
    ]
    
    # Logging settings
    LOG_LEVEL: str = os.environ.get('LOG_LEVEL', 'INFO')

# Global config instance
config = Config()