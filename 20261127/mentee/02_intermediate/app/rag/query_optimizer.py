"""I-01/I-02: Query Rewrite 및 Multi-query 시 원 질문의 명시적 보고서 ID를 보존한다."""
import json
from time import perf_counter
from langchain_core.prompts import ChatPromptTemplate
from app.rag.ids import explicit_ids
from app.services.errors import llm_error

REWRITE_PROMPT = ChatPromptTemplate.from_messages([
    ('system', '기술 보고서 검색을 위해 원 질문을 보완하는 검색 질의 2개를 JSON 문자열 배열로만 반환하라. '
               '원 질문에 RPT-번호 또는 보고서 번호가 있으면 반드시 유지하고 다른 번호를 추가하지 마라.'),
    ('human', '원 질문: {query}'),
])


def preserve_queries(original: str, candidates: list[str]) -> list[str]:
    """원본 질의를 최우선으로 유지하고, 명시 ID가 훼손되거나 다른 ID가 섞인 확장 질의를 제거한다."""
    orig_ids = explicit_ids(original)
    result = [original.strip()]
    seen = {original.strip()}
    for item in candidates or []:
        if not isinstance(item, str):
            continue
        q = item.strip()
        if not q or q in seen or len(q) > 300:
            continue
        q_ids = explicit_ids(q)
        # 원 질문에 명시 ID가 있을 때, 다른 ID가 들어가거나 기존 ID가 누락되면 제외
        if orig_ids and (not q_ids or not q_ids <= orig_ids):
            continue
        seen.add(q)
        result.append(q)
    return result


class QueryOptimizer:
    """LLM 기반 Query Rewrite/Multi-query 확장기 (실패 시 원 질문 단독 폴백 없이 예외 처리)."""
    def __init__(self, settings, model_factory):
        self.settings = settings
        self.model_factory = model_factory

    def queries(self, query: str, meter) -> list[str]:
        model = self.model_factory()
        try:
            meter.reserve('model')
            start = perf_counter()
            msg = (REWRITE_PROMPT | model).invoke({'query': query})
            meter.record('query_rewrite', start, getattr(msg, 'usage_metadata', None))
            parsed = json.loads(msg.content) if isinstance(msg.content, str) else []
            if not isinstance(parsed, list):
                parsed = []
            return preserve_queries(query, parsed)[:3]
        except Exception as exc:
            raise llm_error(exc) from None


"""
[코드 요약]
- preserve_queries는 원 질문을 항상 첫 번째로 유지하고 explicit_ids 집합을 훼손한 확장 질의를 필터링한다.
- QueryOptimizer는 LLM으로 최대 2개의 보조 검색 질의를 생성한 뒤 preserve_queries로 안전하게 정제한다.
"""
