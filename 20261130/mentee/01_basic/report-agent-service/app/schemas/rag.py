from typing import Annotated, Literal
from pydantic import StringConstraints
from app.schemas.agent import Contract, Category, Source

# Direct RAG에서는 원 질문을 검색 질문으로 사용한다.
RagQuestion = Annotated[str, StringConstraints(
    strict=True, strip_whitespace=True, min_length=5, max_length=300
)]

class RagAskRequest(Contract):
    # Direct RAG 요청 시 공백 제거 및 길이(5-300자) 검증을 수행하는 RagQuestion 타입 적용
    question: RagQuestion
    category_code: Category | None = None

class RagAskResponse(Contract):
    request_id: str
    status: Literal['completed', 'insufficient_evidence']
    answer: str
    sources: list[Source]
    latency_ms: float

"""
[코드 요약]
- Direct RAG API(/api/v1/rag/ask)의 요청(RagAskRequest) 및 응답(RagAskResponse) 스키마를 정의합니다.
- question 필드에 strict=True, strip_whitespace=True, 길이 5-300자 제약이 적용된 RagQuestion 타입을 사용합니다.
- 모든 스키마는 Contract(extra='forbid')를 상속해 정의되지 않은 입력 필드를 차단합니다.
"""
