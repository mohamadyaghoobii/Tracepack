from fastapi import APIRouter
from app.schemas import AnalyzeRequest, AnalyzeResponse, ExampleItem, RuleInfo
from app.services.analyzer import analyze
from app.services.examples import list_examples
from app.services.rules import list_rules

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
def ready() -> dict[str, str]:
    return {"status": "ready"}


@router.get("/api/rules", response_model=list[RuleInfo])
def rules() -> list[RuleInfo]:
    return list_rules()


@router.get("/api/examples", response_model=list[ExampleItem])
def examples() -> list[ExampleItem]:
    return list_examples()


@router.post("/api/analyze", response_model=AnalyzeResponse)
def analyze_input(request: AnalyzeRequest) -> AnalyzeResponse:
    return analyze(request)
