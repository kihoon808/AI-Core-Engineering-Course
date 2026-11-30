"""Day31 07-B: FastAPI와 기존 LangChain Agent의 연결."""
from uuid import uuid4
import logging
from fastapi import APIRouter, Request
from app.schemas.agent import AskRequest, AskResponse
from app.services.metrics import Meter
from app.services.errors import ServiceError
from app.rag.ids import explicit_ids

router = APIRouter(prefix='/api/v1')
logger = logging.getLogger('uvicorn.error')

@router.post('/agent/ask', response_model=AskResponse)
def ask(body: AskRequest, request: Request):
    # 유효하지 않은 사용자 ID는 GPU·DB·LLM 실행 전에 거절한다.
    explicit_ids(body.question)
    runtime = request.app.state.get_runtime()
    runtime.health()
    request_id = str(uuid4())
    meter = Meter(runtime.settings)
    try:
        # Runtime에 조립된 AgentService에 요청 ID, 요청 Body, 요청 전용 Meter를 전달해 실행
        result = runtime.agent.ask(request_id, body, meter)
    except ServiceError as exc:
        logger.warning('agent request=%s error=%s metrics=%s', request_id, exc.code, meter.summary())
        raise
    # Ledger 원문이나 Prompt가 아닌 안전한 수치만 기록한다.
    logger.info('agent request=%s status=%s metrics=%s', request_id, result['status'], meter.summary())
    return result

"""
[코드 요약]
- FastAPI /api/v1/agent/ask 엔드포인트를 정의하는 Agent API 라우터입니다.
- 요청 전 explicit_ids 검증과 runtime.health() 점검을 수행하고 요청별 Meter를 생성합니다.
- Runtime에 조립된 AgentService.ask()를 호출해 AskResponse를 반환합니다.
"""
