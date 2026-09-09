from pydantic_settings import BaseSettings

class Settings(BaseSettings):

    REDIS_URL: str = "redis://localhost:6379"
    OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"
        extra = "ignore"