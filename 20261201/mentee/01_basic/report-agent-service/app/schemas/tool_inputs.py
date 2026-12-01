"""모델에 노출되는 업무 인수와 서버가 주입하는 호출 ID를 분리한다."""
from typing import Annotated
from pydantic import Field, StrictInt, StringConstraints
from app.schemas.agent import Contract, Category, Query, ReportId, K

Keyword = Annotated[str, StringConstraints(strict=True, strip_whitespace=True,
                                          min_length=1, max_length=100)]

class RagInput(Contract):
    query: Query
    category_code: Category | None = None
    k: K = 3

class LookupInput(Contract):
    report_id: ReportId

class TitleSearchInput(Contract):
    # 공백 제거 및 길이(1-100자) 제약이 적용된 Keyword 타입으로 제목 검색어 검증
    keyword: Keyword
    category_code: Category | None = None
    limit: Annotated[StrictInt, Field(ge=1, le=5)] = 5

class DetailInput(Contract):
    # 양의 bigint 범위(1 이상)만 허용하는 ReportId 타입으로 상세 조회 ID 검증
    report_id: ReportId

class CountInput(Contract):
    category_code: Category | None = None

INPUTS = {'rag_search': RagInput, 'lookup_status': LookupInput,
          'search_by_title': TitleSearchInput, 'get_report_detail': DetailInput,
          'count_reports_by_category': CountInput}

"""
[코드 요약]
- 5개 Tool(rag_search, lookup_status, search_by_title, get_report_detail, count_reports_by_category)의 Pydantic 입력 스키마를 정의합니다.
- TitleSearchInput에는 Keyword(1-100자)와 limit(1-5), DetailInput에는 ReportId(양의 bigint)를 적용해 비정상 인자를 차단합니다.
- 모든 스키마는 Contract(strict=True, extra='forbid')를 상속해 정의되지 않은 추가 필드를 거절합니다.
"""
