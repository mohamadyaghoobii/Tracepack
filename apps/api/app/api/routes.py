from fastapi import APIRouter

from app.ai import get_provider
from app.analysis import analyze
from app.core.settings import get_settings
from app.schemas import (
    AIRemediateRequest,
    AIResponse,
    AISummaryRequest,
    AnalyzeRequest,
    AnalyzeResponse,
    ExampleItem,
    RuleInfo,
)
from app.services.examples import list_examples
from app.services.rules import list_rules

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready() -> dict[str, object]:
    settings = get_settings()
    return {"status": "ready", "version": settings.app_version, "ai_enabled": settings.ai_enabled}


@router.get("/api/rules", response_model=list[RuleInfo])
def rules() -> list[RuleInfo]:
    return list_rules()


@router.get("/api/examples", response_model=list[ExampleItem])
def examples() -> list[ExampleItem]:
    return list_examples()


@router.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_input(request: AnalyzeRequest) -> AnalyzeResponse:
    return analyze(request)


@router.post("/api/ai/summarize", response_model=AIResponse)
def ai_summarize(request: AISummaryRequest) -> AIResponse:
    provider = get_provider()
    return provider.respond(provider.summarize(request.result))


@router.post("/api/ai/remediate", response_model=AIResponse)
def ai_remediate(request: AIRemediateRequest) -> AIResponse:
    provider = get_provider()
    return provider.respond(provider.remediate(request.finding))
