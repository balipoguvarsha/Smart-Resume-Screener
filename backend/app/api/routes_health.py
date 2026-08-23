"""
System Health and diagnostics API route.
"""
from fastapi import APIRouter
from backend.app.core.config import get_settings
from backend.app.llm.factory import get_llm_provider

router = APIRouter(tags=["Health & Status"])


@router.get("/health", summary="Application health check and configuration status")
def health_check():
    """Returns application status, version, and active LLM provider configuration."""
    settings = get_settings()
    llm_provider = get_llm_provider()
    
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "llm_provider_configured": settings.LLM_PROVIDER,
        "llm_provider_active": llm_provider.get_provider_name(),
        "weights": {
            "baseline_weight": settings.BASELINE_WEIGHT,
            "semantic_weight": settings.SEMANTIC_WEIGHT,
        },
        "thresholds": {
            "shortlist": settings.SHORTLIST_THRESHOLD,
            "review": settings.REVIEW_THRESHOLD,
        }
    }
