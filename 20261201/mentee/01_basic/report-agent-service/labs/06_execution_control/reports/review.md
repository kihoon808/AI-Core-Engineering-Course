# Review
- 구현 파일/함수: `tools/verify.py` (`execution_budget`: `D32-B06-01` `tool_calls <= max_tool_calls`, `D32-B06-02` `model_calls <= max_model_calls`)
- 실제 입력/출력: `Meter.summary()`와 `Settings` 비교 후 호출 상한·fatal 이후 예약 거절·Timeout(504) 계약 검증
- 실행 증거(키·원문 제외): `python -m tools.run_lab 06` -> **11 passed in 2.61s** (`outputs/lab_06_fixture.json`)
- 실패 원인 및 해결: 해당 없음 (결정적 Meter 및 ScriptedModel SDK 테스트 모두 통과)
