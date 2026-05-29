from pydantic_settings import BaseSettings

class Settings(BaseSettings):

    MONGO_URL: str
    REDIS_URL: str
    HF_TOKEN: str

    class Config:
        env_file = ".env"