from pydantic import BaseModel, Field, HttpUrl
from typing import Any

class LinkAnalysisRequest(BaseModel):
    url: HttpUrl

class LinkAnalysisResponse(BaseModel):
    success: bool
    website: str
    brand: dict[str, Any]
    analysis: dict[str, Any]
