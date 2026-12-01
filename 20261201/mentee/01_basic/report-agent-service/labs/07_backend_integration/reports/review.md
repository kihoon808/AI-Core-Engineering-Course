# Review
- 구현 파일/함수: `app/api/agent.py` (`D32-B07-01` `runtime.agent.ask(request_id, body, meter)`, `D32-B07-02` `return result`)
- 실제 입력/출력: `AskRequest` -> `AskResponse` (`status`, `answer`, `sources`, `tool_trace`, `tool_results`, `validation`, `latency_ms`) 및 422/500/Runtime DI 검증
- 실행 증거(키·원문 제외): `python -m tools.run_lab 07` -> **28 passed in 1.09s** (`outputs/lab_07_fixture.json`)
- 실패 원인 및 해결: 해당 없음 (Fixture HTTP 계약 테스트 28건 통과)
