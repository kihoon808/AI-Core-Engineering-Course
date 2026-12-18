"""I-08: Intermediate 전용 RAG Debug API (API-02 POST /api/v1/rag/debug)."""
from fastapi import APIRouter, Request
from app.schemas.agent import DebugRequest
from app.services.metrics import Meter

router = APIRouter(prefix='/api/v1')


@router.post('/rag/debug')
def debug_rag(body: DebugRequest, request: Request):
    """Query Rewrite, Retrieval 전후 순위, Distance, Reranker Score 및 단계별 latency를 반환한다."""
    runtime = request.app.state.get_runtime()
    runtime.health()
    meter = Meter(runtime.settings)
    docs, info = runtime.pipeline.retrieve(body.query, body.category_code, body.top_k, meter)
    return {
        **info,
        'result_count': len(docs),
        'metrics': meter.summary(),
    }


"""
[코드 요약]
- POST /api/v1/rag/debug 엔드포인트를 제공해 검색 후보의 Rerank 전후 순위·점수 변화를 조회한다.
- DebugRequest로 query, category_code, top_k를 검증하고 Meter로 단계별 지연 시간을 함께 반환한다.
"""
