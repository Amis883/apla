from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite:///./apla.db"
    postgres_url: str = ""  # set automatically by Vercel/Neon storage integrations
    jwt_secret: str = "change-me"
    jwt_expire_minutes: int = 60 * 24 * 7

    anthropic_api_key: str = ""
    claude_model: str = "claude-sonnet-5-5"

    # ---- Portfolio mode: the public site only offers the demo (no sign-up, no uploads, no personal data).
    demo_only: bool = False

    # ---- Payments: OFF for the free launch. Set PAYMENTS_ENABLED=true (plus the
    # four STRIPE_* values) only when you are ready to charge.
    payments_enabled: bool = False
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_pro: str = ""
    stripe_price_elite: str = ""

    # ---- Usage limits (protect your Anthropic bill). 0 = no limit.
    daily_resumes_per_user: int = 5      # resume generations per user per day
    daily_ai_calls_per_user: int = 40    # all AI calls (uploads of images, profile builds, resumes)
    daily_ai_calls_global: int = 500     # all users together, per day
    signups_per_ip_per_hour: int = 5
    logins_per_ip_per_15min: int = 20

    frontend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:8000"
    max_upload_mb: int = 4  # Vercel rejects request bodies > 4.5 MB
    max_files_per_upload: int = 20


settings = Settings()
