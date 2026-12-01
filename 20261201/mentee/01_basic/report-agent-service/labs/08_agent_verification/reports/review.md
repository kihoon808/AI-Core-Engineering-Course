# Review
- 구현 파일/함수: `tools/verify.py` (`verify_answer`: `D32-B08-01` `out.status == 'completed'`, `D32-B08-02` `required <= found and out.validation.required_tools_observed`)
- 실제 입력/출력: `AskResponse` 계약, 필수 Tool 실행 여부, `[RPT-번호]` 인용 일치, DB 스냅샷 불변성 검증
- 실행 증거(키·원문 제외): `python -m tools.run_lab 08` -> **21 passed, 1 failed** (`test_08_rag_sdk.py::test_model_output_error` — 기존 제공 `pipeline.py`의 `RPT-999999` 미차단 케이스)
- 실패 원인 및 해결: `tools/verify.py`의 `D32-B08-01`, `D32-B08-02` 검증 로직은 정상 통과했으며, `test_08_rag_sdk.py` 1건은 제공된 `pipeline.py` 계약 검사 범위 이슈로 확인됨
