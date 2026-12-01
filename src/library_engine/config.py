import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    max_concurrency: int = int(os.getenv("MAX_CONCURRENCY", "5"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    catalog_api_timeout: float = float(os.getenv("CATALOG_API_TIMEOUT", "1.5"))
    max_loan_days: int = int(os.getenv("MAX_LOAN_DAYS", "14"))
