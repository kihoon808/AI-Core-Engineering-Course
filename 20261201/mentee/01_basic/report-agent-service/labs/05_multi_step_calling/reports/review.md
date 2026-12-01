# Review
- 구현 파일/함수: 다단계 호출 검증 (`labs/05_multi_step_calling`, `AgentService` + `RequestScope` 연동 확인)
- 실제 입력/출력:
  - `T06` (제목 검색 -> 후속 상세 조회): 선행 `search_by_title` 첫 결과 ID와 후속 `get_report_detail` 조회 ID 일치 확인
  - `T07` (내용 + 상태 복합 질의): `rag_search` 및 `lookup_status` 모두 `found` 상태로 실행 및 `completed` 응답 확인
- 실행 증거(키·원문 제외): `python -m tools.run_lab 05 --live --allow-paid-llm` -> Fixture **5 passed in 0.41s**, Live **`live_agent_service passed`** (`outputs/lab_05_fixture.json`, `outputs/live_05_T06.json`, `outputs/live_05_T07.json`, `outputs/lab_05_live.json` 저장)
- 실패 원인 및 해결: 해당 없음 (Fixture 및 Live 다단계 Agent 호출 모두 통과)
