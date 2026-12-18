# Day30 · 02_intermediate · LangChain AI Technical Report Agent 리뷰

## 1. 구현 내역 (Basic + Intermediate 확장)
- 공통 파일 준비: `common/prepare_project.py`를 통해 `requirements.txt`, `pytest.ini`, `data/evaluation/`, `test/`(000~016) 복사 완료 및 `common/tests/02_intermediate` 테스트 반영
- `app/schemas/agent.py`, `app/schemas/tools.py`: `StructuredModelAnswer`(`status_report_ids` 포함), `RagToolArgs`, `StatusToolArgs`(`strict=True`, `extra='forbid'`, `InjectedToolCallId`) 구현
- `app/rag/query_optimizer.py`: `preserve_queries` (원 질문 및 명시적 `explicit_ids` 보존) 및 `QueryOptimizer` 구현
- `app/api/rag.py`, `app/main.py`: `API-02 POST /api/v1/rag/debug` 엔드포인트 등록 및 `create_app` 완성
- `app/agent.py`: `ProviderStrategy(StructuredModelAnswer)` 및 `status_report_ids` 실측 실행 ID 대조 검증 구현
- `app/evaluation/retrieval_eval.py`, `app/evaluation/debug_report.py`: `Recall@k`/`MRR` 계산(`scores`) 및 `dataset_changed`/Rerank 전후 진단(`diagnose`) 구현

## 2. 검증 결과
- **최신 오프라인 단위/계약/HTTP/SQL/평가 테스트 (`pytest tests/ -q -ra`)**: **46 passed in 2.32s**
- **사전 점검 (`python -m scripts.preflight`)**: `db: ready`, `database: report_agent_lab`, `pgvector: 0.8.1`, `eligible_vectors: 180`, `gpu: cuda:0`, `llm: configured` 확인(종료 코드 0).
- **실측 검증 (`python -m scripts.verify_live --allow-paid-llm`)**:
  - `gpt-4o-mini` 기준에서는 `rag_only`(`rag_citation`), `both`(`agent_citation`), `no_answer`(`invalid_model_json`) 3건에서 출력 계약 위반이 발생했습니다.
  - `gpt-4.1-mini` 전환 및 스키마·프롬프트 보완 후 총 14개 점검 항목 중 **13건 `observed` 통과**, **1건 `failed`**를 기록했습니다([outputs/live_checks.json](../outputs/live_checks.json)).
    - 통과(`observed`): `T-01`, `T-02-before`, `T-01-test-ids`, `T-03-vector`, `T-03/T-05`, `T-06-lookup`, `T-04/T-06-rag`, `T-07/T-09/T-10-db_only`, `both`, `no_answer`, `missing`, `T-02-after`, `T-02-unchanged`(`equal: true`)
    - 실패(`failed`): `T-07/T-09/T-10-rag_only` (`OUTPUT_CONTRACT_ERROR`, `unverified_status_report_ids` — 모델이 `lookup_status`를 호출하지 않고 `rag_search` 응답의 `report_id` 63을 `status_report_ids`에 포함해 엄격 상태 조회 검증에 의해 차단됨)
- **실패 1건의 의미 (서버 검증기의 의도적 차단)**:
  - 위 `T-07/T-09/T-10-rag_only` 실패는 DB, GPU(`cuda:0`), Tool 실행, API 연동 결함이 아니라 **서버 측 출력 검증기**(`Validator`)가 상태 조회 계약을 **의도적으로 차단한 결과**입니다.
  - 본 시스템은 LLM이 실제로 `lookup_status` Tool을 호출하지 않았음에도 `status_report_ids`에 `report_id`를 채워 반환하는 환각·계약 위반을 감지하면, 검증되지 않은 상태 조회 결과를 그대로 노출하지 않고 `OUTPUT_CONTRACT_ERROR`로 즉시 차단하도록 설계되어 있습니다.
