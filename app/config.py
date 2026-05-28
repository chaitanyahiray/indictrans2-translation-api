from pydantic_settings import BaseSettings
import os
from typing import List

class Settings(BaseSettings):
    APP_NAME: str = "IndicTrans2 MongoDB API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Model
    MODEL_PATH: str = os.path.join("models", "indictrans2-en-indic")
    MODEL_VERSION: str = "dist-200M-v1"

    # Database
    MONGODB_URL: str = "mongodb://localhost:27017"
    DATABASE_NAME: str = "indic_translations"
    COLLECTION_NAME: str = "cache"

    # API Security
    API_KEY: str = "dev-key-12345"

    # Translation
    MAX_TEXT_LENGTH: int = 5000
    CHUNK_SIZE: int = 400
    
    SUPPORTED_LANGS: List[str] = ["eng_Latn", "hin_Deva", "mar_Deva", "ben_Beng", "tam_Taml", "tel_Telu", "guj_Gujr", "kan_Knda", "mal_Mlym", "pan_Guru"]

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

