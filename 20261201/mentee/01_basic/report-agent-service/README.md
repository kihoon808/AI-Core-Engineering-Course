# Day32 · 01_basic · 5-Tool AI Report Agent Service

## 1. 전체 아키텍처 요약

```text
Client (HTTP)
  └─> FastAPI (/api/v1/agent/ask, /api/v1/rag/ask, /health)
        └─> Runtime (Lazy DI: Settings · Repository · E5 · Reranker · RagService · AgentService)
              ├─> Direct RAG API: RagService.ask -> RagPipeline (E5 + pgvector + Cross-Encoder + LCEL)
              └─> Agent API: AgentService.ask (create_agent + RequestScope + CallLimitMiddleware + Meter)
                    ├─> Tool 1: rag_search (의미 검색 + 본문 근거 생성)
                    ├─> Tool 2: lookup_status (인덱싱 상태·revision·embedding_fresh 조회)
                    ├─> Tool 3: search_by_title (제목 포함 문자열 검색, 최대 5건)
                    ├─> Tool 4: get_report_detail (단건 메타데이터 + 본문 preview 최대 3000자)
                    └─> Tool 5: count_reports_by_category (6종 카테고리별 0건 포함 집계)
                          └─> Validator & verify.py (출처 [RPT-번호] 인용 일치 · 호출 상한 · DB 불변성 검증)
```

## 2. 실습(01-08) 수행 및 검증 요약

- **전체 통합 테스트 (`pytest -q -ra`)**: **116 passed, 1 failed in 2.99s** (`test_08_rag_sdk.py::test_model_output_error` 1건 외 전체 통과)


| 단계   | 주제                | 핵심 구현 TODO                                       | 검증 결과 (Fixture / Live)                                      | 리뷰                                                       |
| :----- | :------------------ | :--------------------------------------------------- | :-------------------------------------------------------------- | :--------------------------------------------------------- |
| **01** | Agent Baseline      | 환경·DB·Day31 기준선 점검                          | Fixture**6 passed** / Live(`baseline_day31` RAG 인용 차단 확인) | [review.md](labs/01_project_setup/reports/review.md)       |
| **02** | Tool Schema         | `D32-B02-01/02` (`TitleSearchInput`, `DetailInput`)  | Fixture**22 passed** (`outputs/tool_schemas.json`)              | [review.md](labs/02_tool_schema/reports/review.md)         |
| **03** | SQL Tools           | `D32-B03-01/02/03` (`title`, `detail`, `count` Tool) | Fixture**8 passed** / Live **`live_sql passed`**                | [review.md](labs/03_sql_tools/reports/review.md)           |
| **04** | Agent Registration  | `D32-B04-01/02` (5개 Tool 등록)                      | Fixture**15 passed** / Live **`live_agent_service passed`**     | [review.md](labs/04_agent_registration/reports/review.md)  |
| **05** | Multi-step Calling  | 선행 제목 검색 -> 후속 상세 조회 & 복합 질의         | Fixture**5 passed** / Live **`live_agent_service passed`**      | [review.md](labs/05_multi_step_calling/reports/review.md)  |
| **06** | Execution Control   | `D32-B06-01/02` (`tool_calls`/`model_calls` 상한)    | Fixture**11 passed**                                            | [review.md](labs/06_execution_control/reports/review.md)   |
| **07** | Backend Integration | `D32-B07-01/02` (`/api/v1/agent/ask` 연결)           | Fixture**28 passed**                                            | [review.md](labs/07_backend_integration/reports/review.md) |
| **08** | Agent Verification  | `D32-B08-01/02` (`completed` 및 필수 Tool 검사)      | Fixture**21 passed, 1 failed**                                  | [review.md](labs/08_agent_verification/reports/review.md)  |

---

# Day32 · 01_basic · mentee

Day31에서 확장한 5개 Tool 기반 report-agent-service. 한 프로젝트에서 실습 01~08 순서로 진행합니다.

## 준비 (Windows 11 / VS Code / Git Bash)

기존 CUDA venv 활성화. 새 DB/재인덱싱/CPU fallback 금지.

```bash
python -m tools.preserve_torch
python -m pip install -r requirements.txt -c outputs/torch_constraints.txt
python -m pip check
test -f .env || cp .env.example .env
```

기존 DB URL, API Key, Model을 .env에 설정. 기존 환경변수가 우선.
실습 01은 비교용 Day31 프로젝트를 별도 프로세스에서 사용하며 현재 .env를 전달합니다. 실제 LLM 호출에는 비용이 발생합니다.

```bash
python -m tools.run_lab 01 --live --allow-paid-llm
python -m tools.run_lab 02
python -m tools.run_lab 03 --live
python -m tools.run_lab 04 --live --allow-paid-llm
python -m tools.run_lab 05 --live --allow-paid-llm
python -m tools.run_lab 06
```

실습 07에서 TODO 완료 후 별도 터미널에서 `python -m app.main` (127.0.0.1:8000).

```bash
python -m tools.run_lab 07 --live --allow-paid-llm
python -m tools.run_lab 08 --live --allow-paid-llm
python -m pytest -q -ra
```

Swagger: http://127.0.0.1:8000/docs. Postman Collection 제공.
실습 04~05에서는 HTTP가 아닌 실제 AgentService를 직접 호출합니다. 07~08에서는 실제 HTTP를 사용합니다. 07/08에는 앞 단계의 검증 TODO 완료가 필요합니다. SQL 결과와 DB 상태의 비교는 외부 변경이 없는 실습 DB를 전제로 합니다.
`--report-id 63 --keyword RAG --missing-id 999999` 기본값은 예시. 실제 적격 ID/검색어/부재 ID를 확인 후 변경. 제목 검색어는 큰따옴표 없는 문자열을 전달.
모델이 Tool을 적절히 선택하지 못하면 incomplete이며 통과로 기록하지 않습니다. API Key, Context, DB URL은 Git에 올리지 마세요. 로컬 결과에도 보고서 Preview가 있을 수 있으므로 외부 공유 금지.
실습 02의 TODO 표현은 `__todo__(...)` 전체를 정답 표현으로 교체합니다. 미완성 상태는 명시적 오류를 발생시킵니다.

## 순서

1. `labs/01_agent_baseline/README.md`
2. `labs/02_tool_schema/README.md`
3. `labs/03_sql_tools/README.md`
4. `labs/04_agent_registration/README.md`
5. `labs/05_multi_step_calling/README.md`
6. `labs/06_execution_control/README.md`
7. `labs/07_backend_integration/README.md`
8. `labs/08_agent_verification/README.md`

## 보충 안내

- 강의 페이지/파일 연결: `docs/LECTURE_CODE_MAP.md`
- 현업 구현 순서: `docs/WORKFLOW_GUIDE.md`
- 각 단계에서 `python -m tools.run_lab NN`은 Fixture 테스트만 실행. SDK skip은 미완료. 전체 pytest는 모든 TODO를 완성한 후 실행.
- 실제 실행은 `--live` 사용. Stage 01의 기존 프로젝트는 실제 DB/LLM을 사용하는 TestClient(HTTP 계약)이며 네트워크 서버는 아님. Stage 07/08에서 실제 Uvicorn HTTP 사용.
- 학생용의 모든 `__todo__(...)` 표현 전체를 필요한 Python 표현으로 대체. 이후 주석은 남겨도 됨.
- 실제 제목이 RAG와 일치하지 않으면 다른 Keyword를 선택. Stage 01의 `--reset-baseline`은 실습 전 새로운 기준 Snapshot이 필요한 경우에만 사용.
- 실행 파일의 .env와 outputs는 로컬 전용.

## 재검수 보완 사항

- 모든 Live 단계는 해당 단계의 Fixture 테스트를 먼저 실행합니다. 실패/skip이면 실제 DB/LLM 요청을 시작하지 않습니다.
- 02는 `outputs/tool_schemas.json`에 Pydantic 계약 및 SDK 공개 Schema(실제 SDK 검사 성공 시)를 저장합니다. 04는 실제 Factory Schema를 별도로 저장하고 SDK 테스트에서 5개 Tool 등록을 검증합니다.
- 06에는 실제 SDK + ScriptedModel 호출 제한 및 Timeout/잘못된 인수 검사를 추가했습니다(유료 호출 없음).
- 07은 Agent 집계뿐 아니라 Direct RAG API까지 실제 호출합니다(기존 계획 대비 RAG 호출 1회 추가). 08에서 전체 Task를 확인합니다.
- 핵심 `app/` 코드는 Day32 강의자료 검수본과 동일합니다. Day32의 TaskSpec은 교육용 제한된 표현을 지원하며 인증·인가가 아닙니다.
