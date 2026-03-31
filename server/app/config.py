from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    # Environment
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://yukjeon:yukjeon_dev@localhost:5434/yukjeon"

    # Security
    SECRET_KEY: str = "change-me-in-production"

    @model_validator(mode="after")
    def validate_secret_key(self) -> "Settings":
        if (
            self.SECRET_KEY == "change-me-in-production"
            and self.ENVIRONMENT != "development"
        ):
            raise ValueError(
                "SECRET_KEY must be changed from the default value "
                "in non-development environments"
            )
        return self

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173"]

    # OAuth - Kakao
    KAKAO_CLIENT_ID: str = ""
    KAKAO_CLIENT_SECRET: str = ""

    # OAuth - Naver
    NAVER_CLIENT_ID: str = ""
    NAVER_CLIENT_SECRET: str = ""

    # Crawling - 공공데이터
    NEIS_API_KEY: str = ""
    DATA_GO_KR_API_KEY: str = ""

    # Crawling - 경기도 공공데이터
    GG_ACADEMY_API_KEY: str = ""
    GG_MARTIAL_ARTS_API_KEY: str = ""
    GG_TUTORING_API_KEY: str = ""

    # Crawling - Kakao REST API
    KAKAO_REST_API_KEY: str = ""

    # Crawling - Database (asyncpg direct connection for crawlers)
    CRAWL_DATABASE_URL: str = "postgresql://yukjeon:yukjeon_dev@localhost:5434/yukjeon"

    # Scheduler
    SCHEDULER_ENABLED: bool = True

    # AI
    CLAUDE_API_KEY: str = ""
    OPENAI_API_KEY: str = ""


settings = Settings()
