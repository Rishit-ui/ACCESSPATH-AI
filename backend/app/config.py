from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: str = "development"
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    cors_origins: str = "http://localhost:3000"
    rate_limit_store: str = "memory"
    rate_limit_redis_url: str | None = None
    login_ip_limit: int = 20
    login_account_failure_limit: int = 5
    login_window_seconds: int = 900
    trusted_proxy_ips: str = ""

    @model_validator(mode="after")
    def validate_production_security(self):
        if self.app_env.lower() == "production":
            if len(self.jwt_secret) < 32 or self.jwt_secret.startswith("replace-with-"):
                raise ValueError("JWT_SECRET must be a non-placeholder secret of at least 32 characters in production.")
            if "*" in self.cors_origin_list:
                raise ValueError("CORS_ORIGINS cannot contain a wildcard in production.")
            if self.rate_limit_store != "redis" or not self.rate_limit_redis_url:
                raise ValueError("Production requires RATE_LIMIT_STORE=redis and RATE_LIMIT_REDIS_URL.")
        if self.rate_limit_store not in {"memory", "redis"}:
            raise ValueError("RATE_LIMIT_STORE must be memory or redis.")
        if min(self.login_ip_limit, self.login_account_failure_limit, self.login_window_seconds) < 1:
            raise ValueError("Login rate-limit configuration values must be positive.")
        return self

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
