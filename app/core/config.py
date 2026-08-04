from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_REDIRECT_URI: str

    DATABASE_URL: str

    # Used by Starlette SessionMiddleware to sign/encrypt the session cookie.
    # Must be a long, random, secret string — loaded from .env.
    SECRET_KEY: str

    class Config:
        env_file = ".env"


settings = Settings()