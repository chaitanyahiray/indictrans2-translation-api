from pydantic import BaseModel, Field, validator
from typing import List, Optional
from app.config import settings

class TranslateRequest(BaseModel):
    text: str = Field(..., max_length=settings.MAX_TEXT_LENGTH)
    source: str = "eng_Latn"
    target: str = "mar_Deva"
    force_refresh: bool = False

    @validator("text")
    def text_not_empty(cls, v):
        if not v.strip():
            raise ValueError("text cannot be empty")
        return v.strip()

    @validator("source", "target")
    def lang_supported(cls, v):
        if v not in settings.SUPPORTED_LANGS:
            raise ValueError(f"Language '{v}' not supported. Supported: {settings.SUPPORTED_LANGS}")
        return v

class TranslateResponse(BaseModel):
    translated: str
    source: str
    target: str
    cached: bool = False
    model_version: str

class BatchTranslateRequest(BaseModel):
    texts: List[str]
    source: str = "eng_Latn"
    target: str = "mar_Deva"
    force_refresh: bool = False

class BatchTranslateResponse(BaseModel):
    results: List[TranslateResponse]
    total: int
