"""I-06: LangChain Tool 입력 스키마를 명시적 Pydantic BaseModel로 분리한다."""
from typing import Annotated
from langchain_core.tools import InjectedToolCallId
from pydantic import BaseModel, ConfigDict
from app.schemas.agent import Category, K, Query, ReportId


class RagToolArgs(BaseModel):
    """rag_search Tool 입력 계약: strict=True, extra='forbid' 적용."""
    model_config = ConfigDict(extra='forbid', strict=True)
    query: Query
    category_code: Category | None = None
    k: K = 3
    tool_call_id: Annotated[str, InjectedToolCallId]


class StatusToolArgs(BaseModel):
    """lookup_status Tool 입력 계약: report_id는 엄격한 정수(str 거절)."""
    model_config = ConfigDict(extra='forbid', strict=True)
    report_id: ReportId
    tool_call_id: Annotated[str, InjectedToolCallId]


"""
[코드 요약]
- RagToolArgs와 StatusToolArgs는 Pydantic strict=True 및 extra='forbid'로 잘못된 타입·미등록 필드를 차단한다.
- InjectedToolCallId가 적용된 tool_call_id는 모델 입력이 아닌 서버 런타임에서 주입된다.
"""
