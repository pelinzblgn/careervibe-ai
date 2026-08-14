from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Settings:
    app_name: str = "CareerVibe AI"
    version: str = "5.0.0"
    database_path: Path = Path(os.getenv("CAREERVIBE_DB", "data/careervibe.db"))
    max_upload_mb: int = int(os.getenv("CAREERVIBE_MAX_UPLOAD_MB", "5"))
    max_text_chars: int = int(os.getenv("CAREERVIBE_MAX_TEXT_CHARS", "120000"))
    report_dir: Path = Path(os.getenv("CAREERVIBE_REPORT_DIR", "data/reports"))


settings = Settings()
