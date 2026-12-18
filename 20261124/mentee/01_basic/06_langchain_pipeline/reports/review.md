# 실행 기록 (직접 작성)

- 선택 단계 / 실습: 기본필수 / Day27 실습 06 (06_langchain_pipeline)
- 실행 날짜와 Python Interpreter: 2026-11-24 / `c:\Projects\Workspace\.venv\Scripts\python.exe` (Python 3.13.14)
- 실행 모드: offline_fixture (`offline_fixture`, 교육용 고정 응답 및 Fixture 검색 사용)
- 요청 질문과 Category: Q02 ("그럼 취소는 어떻게 해?") / 시설
- Query Rewrite의 원 질문과 검색용 질문:
  - 원 질문 (`original_question`): "그럼 취소는 어떻게 해?"
  - 검색용 질문 (`search_query`): "회의실 예약을 취소하는 방법은?"
- Candidate ID -> Rerank ID -> Context included ID:
  - Candidate/Rerank: `['FAC-102-C1', 'FAC-103-C1', 'FAC-104-C1', 'FAC-105-C1', 'FAC-109-C1']`
  - Context included: `['FAC-102-C1', 'FAC-103-C1']`
- 답변과 출처 문서의 실제 내용 대조:
  - 응답: `[교육용 고정 응답] 회의실 예약을 취소하려면 예약 시스템의 나의 예약 메뉴에서 취소를 선택합니다. 시작 2시간 전까지 취소할 수 있습니다.`
  - `source_ids`: `[1002]` -> `sources[0].citation_id = 1002` (`FAC-102-C1`)와 정상 연결됨.
- 실패 또는 예상과 다른 결과: 초기 구현 시 `RagRequest` 스키마(`query` 필수, `extra='forbid'`)와 불일치해 `ValidationError` 발생 -> `question`을 `query`로 수정하고 불필요한 `role` 제거 후 통과.
- 고친 TODO와 이유:
  - `D27-06-B01` (`prepare_pipeline_request`): `RagRequest` 스키마에 맞춰 `query`, `history`, `category` 반환.
  - `D27-06-B02` (`wire_langchain_pipeline`): `create_rag_pipeline(*dependencies, offline=offline)`로 LCEL 체인 조립.
- 다음 개선 가설 (실측 전에 성공으로 단정하지 말 것): 실제 LLM/DB 연결 모드에서도 `trace.original_question` 보존 및 `citation_id` 매핑이 유지되는지 검증 필요.

12.5. LangChain Pipeline 통합 (LangChain Integration, Ch 6)

• 기초 개념: Pipeline과 Stage, 지연 실행(Lazy Execution)
 ◦ Pipeline은 여러 처리 단계를 순서대로 연결한 데이터 흐름이며, Stage는 그 안에서 한 가지 책임만 맡는 독립 처리 단위입니다.
 ◦ LangChain에서 RunnableLambda로 함수를 감싸는 순간에는 실행되지 않으며, 파이프라인에 invoke를 호출하는 시점에 실제 연산이 실행됩니다.

• 기존 RAG Chain 확장 및 질문 필드 분리
 ◦ Day26에서 만든 E5 임베딩, Category/Version 필터, included_ids 기반 출처 검증 규칙은 그대로 유지합니다.
 ◦ Retriever 앞에 Query Rewrite를, Retriever 뒤에 Reranker를 추가하되, 사용자의 원 질문(original_question)과 검색용 질문(search_query)을 반드시 분리해 보관합니다.
 ◦ 최종 LLM 답변 생성 시에는 search_query가 아니라 원래 사용자의 질문(original_question)을 사용합니다.

• 프로젝트 파일 구조와 실행 노드의 역할 분리
 ◦ Explorer의 파일 구조(app/query.py, app/retrieval.py, app/rerank.py, app/pipeline.py, app/api.py)와 파이프라인 실행 노드는 1:1로 고정될 필요가 없습니다.
 ◦ 각 Stage는 단일 책임만 가지며, 기존 coursekit/checkpoints.py의 make_retriever, build_context 같은 검증된 함수를 재사용합니다.

• 단계별 데이터 계약(Data Contract)과 중간값 보존
 ◦ 같은 documents 변수를 덮어쓰면 어느 단계가 품질을 바꿨는지 추적할 수 없으므로 단계별 산출물 이름을 명확히 구분합니다.
 ◦ question / history → search_query / search_queries → candidate_hits(1차 검색 순위·점수) → ranked_hits(재정렬 순위) → context / included_ids → answer / sources 순서로 상태를 보존합니다.
