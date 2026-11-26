from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from google.genai.errors import APIError
from app.schemas import LinkAnalysisRequest, LinkAnalysisResponse
from app.services.website_extractor import WebsiteFetchError, extract_website
from app.services.analysis_service import analyze_website
from app.utils.validators import validate_public_url

app = FastAPI(
    title="AI Website Link Analysis API",
    description="Analyze a public website using Google Gemini.",
    version="1.0.0",
)

@app.get("/health")
async def health():
    return {"success": True, "status": "healthy"}

@app.post("/link-analysis", response_model=LinkAnalysisResponse)
async def link_analysis(payload: LinkAnalysisRequest):
    try:
        url = await validate_public_url(str(payload.url))
        website = await extract_website(url)
        result = await analyze_website(website)
        return {
            "success": True,
            "website": url,
            "brand": result["brand"],
            "analysis": result["analysis"],
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except WebsiteFetchError as exc:
        raise HTTPException(status_code=502, detail=f"Website fetch failed: {exc}")
    except APIError as exc:
        # Preserve Google's status and message so authentication/model errors are visible.
        status = getattr(exc, "code", None) or 502
        message = str(exc)
        if status == 400:
            status = 502
        raise HTTPException(
            status_code=status if isinstance(status, int) and 400 <= status <= 599 else 502,
            detail={
                "message": "Gemini API request failed",
                "provider_error": message,
                "common_fixes": [
                    "Set GEMINI_API_KEY in the project-root .env file.",
                    "Use a Gemini API key from Google AI Studio, not an OAuth token.",
                    "Do not send the key as Authorization: Bearer for the native Gemini API.",
                    "Check that GEMINI_MODEL is available to your Google AI Studio project.",
                ],
            },
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected server error: {exc}")
