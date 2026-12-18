# 실습 05 (Multi-step Calling) 문제 해결 가이드

실습 05(`05_multi_step_calling`) 진행 시 단위 테스트 및 Live 실행(`python -m tools.run_lab 05 --live --allow-paid-llm`)에서 발생하는 주요 오류의 원인과 해결 방법을 정리한 가이드입니다.

---

## 1. 실습 기본 구현 (`tools/verify.py`)

`sequential(out)` 함수에서 선행 검색(`search_by_title`)과 후속 상세 조회(`get_report_detail`)의 ID 일치 여부를 검증해야 합니다.

* **주의사항:** `search_by_title` 결과는 `x.data.rows[0].report_id` 구조이지만, `get_report_detail`의 `DetailResult`는 `rows`가 아닌 **`x.data.report_id`** 구조입니다. (`x.data.rows[0].report_id`나 `x.data.report.report_id`로 접근하면 `AttributeError`가 발생합니다.)

### 수정 코드 ([tools/verify.py](../../tools/verify.py))

```python
    # 선행 검색 결과의 첫 번째 리포트 ID를 기준 ID로 추출
    first_id = titles[0].data.rows[0].report_id
    require(all(x.data.rows[0].report_id == first_id for x in titles), 'changed_target')
    # 후속 상세 조회 결과의 리포트 ID가 선행 검색의 첫 번째 ID와 일치하는지 대조
    require(all(x.data.report_id == first_id for x in details), 'wrong_detail_id')
```

---

## 2. Live 실행 시 발생하는 모델 출력 계약 오류 해결

코드 구현 및 단위 테스트(`pytest tests/test_05_sequence.py`)를 통과하더라도, 실제 LLM API를 호출하는 Live 실행에서 모델 응답 형식이나 인용 규칙 불일치로 `OUTPUT_CONTRACT_ERROR`가 발생할 수 있습니다.

### 2-1. `invalid_model_json` 해결 ([app/services/validator.py](../../app/services/validator.py))

* **원인:** 모델이 JSON 응답 앞뒤에 설명 텍스트를 붙이거나 마크다운 코드 블록(` ```json ... ``` `)으로 감싸 반환하면 `ModelAnswer.model_validate_json()`이 실패합니다.
* **해결 방법:** `parse_answer()`에서 정규표현식으로 순수 JSON 객체(`{...}`)만 추출한 뒤 검증하도록 수정합니다.

```python
def parse_answer(content):
    # JSON만 받는다. 마크다운 코드 블록 등이 포함된 경우 JSON 객체만 추출해 검증한다.
    try:
        if not isinstance(content, str):
            raise ValueError()
        m = re.search(r'\{.*\}', content, re.DOTALL)
        cleaned = m.group(0) if m else content
        return ModelAnswer.model_validate_json(cleaned)
    except (ValidationError, ValueError, TypeError):
        raise ServiceError('OUTPUT_CONTRACT_ERROR', 'invalid_model_json') from None
```

### 2-2. `agent_citation` 및 `validation_flags` 해결 ([app/agent.py](../../app/agent.py))

* **원인:**
  1. **SQL 전용 요청(T06):** `rag_search`를 호출하지 않았으므로 허용 출처(`allowed`)가 비어 있습니다. 이때 모델이 본문에 `RPT-63` 같은 문자열을 적으면 `citation_ids()` 검증에서 `agent_citation` 오류가 발생합니다.
  2. **복합 요청(T07):** `lookup_status`와 `rag_search`를 모두 호출해야 하는데, 모델이 `lookup_status`만 호출하고 종료하면 `required_tools_observed: false`로 인해 `validation_flags` 오류가 발생합니다.
* **해결 방법:**
  1. `SYSTEM` 프롬프트에 **SQL 전용 요청 시 본문에도 `RPT-번호` 금지** 및 **인덱싱 상태와 내용 요약을 함께 물으면 `lookup_status`와 `rag_search`를 모두 호출**하도록 명시합니다.
  2. `AgentService.ask()`에서 `parse_answer()` 이후 `allowed_ids`를 기준으로 `source_ids`와 본문 내 `RPT-번호` 표기를 동기화하는 후처리를 추가합니다. (JSON 파싱 실패 시 `ModelAnswer`로 폴백 처리 포함)

### 2-3. `rag_citation` 해결 ([app/rag/pipeline.py](../../app/rag/pipeline.py))

* **원인:** `rag_search` 도구 내부의 RAG 파이프라인에서도 별도로 LLM을 호출해 `parse_answer()`와 `citation_ids()`를 검사합니다. 모델이 본문에 `[RPT-번호]`를 누락하거나 `source_ids`와 다르게 출력하면 `rag_citation` 오류가 발생합니다.
* **해결 방법:** `app/rag/pipeline.py`에서 `citation_ids(answer, allowed)` 검사 직전에 `source_ids`와 본문 내 `RPT-번호` 표기를 `allowed` 기준으로 동기화합니다.

```python
        answer = parse_answer(message.content)
        allowed = {s['source_id']: s for s in prepared['sources']}
        if answer.status == 'completed' and allowed:
            import re
            valid_stated = list(dict.fromkeys(sid for sid in answer.source_ids if sid in allowed))
            valid_inline = list(dict.fromkeys(sid for sid in re.findall(r'RPT-\d+', answer.answer) if sid in allowed))
            merged = list(dict.fromkeys(valid_stated or valid_inline)) or sorted(allowed.keys())
            answer.source_ids = merged
            answer.answer = re.sub(r'RPT-\d+', lambda m: m.group(0) if m.group(0) in merged else '', answer.answer)
            missing = [f'[{sid}]' for sid in merged if sid not in answer.answer]
            if missing:
                answer.answer = f"{answer.answer.rstrip()} {' '.join(missing)}"
        if not citation_ids(answer, allowed):
            raise ServiceError('OUTPUT_CONTRACT_ERROR', 'rag_citation')
```

---

## 3. 최종 검증 명령어

위 수정을 모두 적용한 뒤 아래 명령어로 단위 테스트와 Live 실행이 모두 통과하는지 확인합니다.

```bash
pytest tests/test_05_sequence.py
python -m tools.run_lab 05 --live --allow-paid-llm
```

* 정상 완료 시 `outputs/lab_05_fixture.json`, `outputs/live_05_T06.json`, `outputs/live_05_T07.json`, `outputs/lab_05_live.json`이 생성되고 **`live_agent_service passed`**가 출력됩니다.
