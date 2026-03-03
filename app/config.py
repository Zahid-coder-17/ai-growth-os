"""
config.py
---------
Centralised configuration for AI Growth OS (v0.3.0 SaaS Edition).
All secrets + tuneable constants live here via pydantic-settings.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- App ---
    app_name: str = "AI Growth OS"
    app_version: str = "0.5.0"
    debug: bool = False
    allowed_origins: str = "http://localhost:3000,http://localhost:3001,http://localhost:8000,http://127.0.0.1:3000,http://127.0.0.1:3001"
    backend_url: str = "http://localhost:8000"


    # --- Database ---
    # Default: SQLite for local dev (zero install).
    # For production set:  DATABASE_URL=postgresql+asyncpg://user:pass@host/db
    database_url: str = "sqlite+aiosqlite:///./ai_growth_os.db"

    # --- JWT ---
    jwt_secret: str = "CHANGE_ME_IN_PRODUCTION_USE_LONG_RANDOM_STRING"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24  # 24 hours


    # --- Hybrid Agentic System ---
    auto_send_mode: bool = False                  # If True: auto-send outreach. Default: queue for review
    max_agent_cycles_per_day: int = 10            # Safety cap: max orchestrator ticks per goal per day
    hot_lead_threshold: float = 6.0               # Lead interest_score (0-10) above which = HOT
    reply_rate_threshold: float = 0.10            # Below 10% reply rate → suggest messaging refresh
    forecast_run_interval_hours: int = 24         # How often predictive agent recalculates forecast
    social_mock_mode: bool = True                # Dev fallback: simulate API calls



    # --- Reddit scraper ---
    reddit_search_path: str = "/search/"
    scraper_max_posts: int = 50
    scraper_timeout: int = 10
    scraper_user_agent: str = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )

    # --- Competitor scraper ---
    competitor_timeout: int = 8
    competitor_max_urls: int = 5

    # --- Text chunking ---
    chunk_min_words: int = 100
    chunk_max_words: int = 800
    chunk_overlap_words: int = 50

    # --- Embeddings ---
    embedding_model: str = "all-MiniLM-L6-v2"

    # --- Chroma ---
    chroma_persist_path: str = "./chroma_db"

    # --- Retrieval ---
    retrieval_top_k: int = 5

    # --- ML analysis ---
    top_keywords_n: int = 10
    min_df: int = 1
    max_features: int = 500

    # --- LLM ---
    # qwen2.5:3b is already downloaded — change to qwen2.5:7b after: ollama pull qwen2.5:7b
    ollama_model: str = "qwen2.5:3b"
    ollama_temperature: float = 0.7

    # --- Razorpay ---
    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""

    # --- Google Analytics 4 ---
    ga_property_id: str = ""
    google_application_credentials: str = ""  # Path to service account JSON

    # --- Vercel (for Landing Page Deployment) ---
    vercel_token: str = ""
    vercel_project_id: str = ""
    vercel_team_id: str = ""

    # --- Email Automation (SendGrid/Resend) ---
    sendgrid_api_key: str = ""
    from_email: str = "growth@yourdomain.com"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
