"""B-05/I-03: 검색 질문과 원래 질문은 구별한다. 명시 ID는 정확히 제한."""
import re
from time import perf_counter
from app.rag.documents import to_document

from app.rag.ids import explicit_ids

class Retriever:
    def __init__(self, repo, embedder):
        self.repo=repo; self.embedder=embedder
    def search(self, query, category_code, top_k, meter, exact_ids=None):
        ids=sorted(explicit_ids(query) if exact_ids is None else exact_ids)
        # 질문 문자열을 E5 384차원 정규화 벡터로 인코딩하고 지연시간을 Meter에 기록
        vec = self.embedder.encode(query, meter)
        start=perf_counter()
        rows=[]
        # ID 지정 시 다른 보고서로 대체하지 않는다. 지정하지 않았다면 일반 의미 검색.
        for rid in ids or [None]:
            # pgvector 코사인 거리 기반 후보 행을 조회해 누적
            rows.extend(self.repo.candidates(vec, category_code, top_k, rid))
        meter.record('pgvector_retrieval',start)
        return [to_document(r) for r in sorted(rows,key=lambda r:(r['distance'],r['report_id']))[:top_k]]

"""
[코드 요약]
- 사용자 질의에서 명시적 보고서 ID(explicit_ids)를 추출하고 E5 임베딩으로 384차원 벡터를 생성합니다.
- Repository.candidates()를 통해 pgvector 코사인 거리(<=>) 기반 후보를 조회하며, ID 명시 시 해당 보고서로 제한합니다.
- 조회 결과를 거리·report_id 순으로 정렬한 뒤 LangChain Document 목록으로 변환해 반환합니다.
"""
