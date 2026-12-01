# Review
- 구현 파일/함수: `app/schemas/tool_inputs.py` (`D32-B02-01` `TitleSearchInput.keyword: Keyword`, `D32-B02-02` `DetailInput.report_id: ReportId`)
- 실제 입력/출력:
  - `TitleSearchInput`: `keyword`(1-100자, 공백 제거), `category_code`(6종 또는 `None`), `limit`(1-5, `bool`/범위 외 거절)
  - `DetailInput`: `report_id`(양의 `bigint`만 허용, 0/음수/문자열/`bool` 거절)
  - 모든 스키마는 `Contract(strict=True, extra='forbid')`로 미정의 추가 SQL 필드 거절
- 실행 증거(키·원문 제외): `python -m tools.run_lab 02` -> **22 passed in 1.98s** (`outputs/lab_02_fixture.json`, `outputs/tool_schemas.json` 저장)
- 실패 원인 및 해결: 해당 없음 (Fixture 및 SDK 공개 Schema 검사 모두 통과)
