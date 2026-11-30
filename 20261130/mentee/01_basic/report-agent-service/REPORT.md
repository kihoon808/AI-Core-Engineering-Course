# Day31 · 01_basic · Report Agent Service 최종 실습 보고서

---

## 1. 핵심 기초 개념 요약

1. **FastAPI + API Contract (`02_api_contract`)**:
   - Pydantic `Strict` 스키마(`RagQuestion`, `RagAskRequest`, `RagAskResponse`)와 `extra='forbid'`로 잘못된 입력을 422 단계에서 차단하고, Router(`rag_router`, `agent_router`)를 통해 HTTP 계약을 분리합니다.
2. **Configuration & Lazy Runtime (`03_runtime`)**:
   - `Runtime` 컨테이너가 `Settings`, `Database`, `Repository`, `E5`, `Reranker`, `RagPipeline`, `RagService`, `AgentService`를 1회 조립해 공유합니다. GPU 모델은 실제 요청 시점까지 Lazy Loading을 유지해 `/health` 점검을 가볍게 유지합니다.
3. **2단계 GPU 검색 파이프라인 (`04_retriever`, `05_context`)**:
   - **1단계(Retriever)**: `intfloat/multilingual-e5-small`(`cuda:0`)로 질의를 384차원 정규화 벡터로 변환한 뒤 `pgvector` 코사인 거리(`<=>`) 기반 후보를 조회합니다.
   - **2단계(Reranker & Context)**: `BAAI/bge-reranker-v2-m3`로 동일 후보 집합의 순위를 재정렬하고, `context_chars` 글자 예산 내에서 JSON 오버헤드까지 고려해 Context와 `sources`를 구성합니다.
4. **LCEL RAG & Tool·Agent 통합 (`06_langchain`, `07_integration`, `08_verification`)**:
   - `RunnableLambda | RAG_PROMPT | model` LCEL 체인으로 근거 기반 답변을 생성하고, `RagService`를 Direct RAG API와 Agent `rag_search` Tool이 공통으로 재사용합니다.
   - 마지막으로 `Validator`와 `acceptance.py`가 본문 `[RPT-번호]` 인용 일치, 필수 Tool 호출, DB 스냅샷 불변성을 검증합니다.

---

## 2. 실습별 구현 및 검증 결과 (01-08 전체)

- **전체 통합 테스트 (`pytest tests/ -q -ra`)**: **99 passed in 6.28s**

| 실습 단계 | 구현 TODO ID | Fixture 검증 결과 | Live 검증 결과 | 리뷰 문서 |
| :--- | :--- | :--- | :--- | :--- |
| **01. Project Setup** | 환경 점검 | **14 passed** (0.60s) | 종료 코드 0 (`environment`, `report_check`, `db_before`) | [review.md](labs/01_project_setup/reports/review.md) |
| **02. API Contract** | `D31-B02-01`, `02` | **8 passed** (0.72s) | - (Stub HTTP 계약 단계) | [review.md](labs/02_api_contract/reports/review.md) |
| **03. Runtime** | `D31-B03-01`, `02` | **2 passed** (4.04s) | 종료 코드 0 (`health`, `lab_03_live`) | [review.md](labs/03_runtime/reports/review.md) |
| **04. Retriever** | `D31-B04-01`, `02` | **6 passed** (0.37s) | 종료 코드 0 (`retrieval_result`, `lab_04_live`) | [review.md](labs/04_retriever/reports/review.md) |
| **05. Context** | `D31-B05-01`, `02` | **2 passed** (0.76s) | 종료 코드 0 (`rerank_before/after`, `context_sources`) | [review.md](labs/05_context/reports/review.md) |
| **06. LangChain** | `D31-B06-01`, `02` | **5 passed** (0.75s) | `OUTPUT_CONTRACT_ERROR` (`rag_citation`, 검증기 의도적 차단) | [review.md](labs/06_langchain/reports/review.md) |
| **07. Integration** | `D31-B07-01`에서 `04` | **Part A 23 passed**, **Part B 11 passed** | - (실습 08에서 통합 확인) | [review.md](labs/07_integration/reports/review.md) |
| **08. Verification** | `D31-B08-01`, `02` | **28 passed** (0.37s) | - (Uvicorn 실서버 실행 후 별도 확인 가능) | [review.md](labs/08_verification/reports/review.md) |

---

## 3. 3줄 요약

1. FastAPI 스키마 계약, Lazy `Runtime` 조립, CUDA E5 + `pgvector` 검색, Cross-Encoder 재정렬, LCEL RAG 및 2-Tool Agent 통합까지 `01_basic` 전 과정(실습 01-08)을 완료했습니다.
2. 전체 단위·계약·SQL·HTTP·인수 테스트(`pytest tests/ -q -ra`)에서 **99개 테스트가 모두 통과(`99 passed in 6.28s`)**했으며, 실습 01·03·04·05의 DB·CUDA 실측 점검도 정상 완료했습니다.
3. 실습 06 Live 실행에서는 모델이 본문 `[RPT-63]` 인용을 누락했을 때 서버 `Validator`가 `OUTPUT_CONTRACT_ERROR(rag_citation)`로 의도적 차단하는 가드레일 동작까지 확인했습니다.
