# basic 실습 요약 및 학습 정리 노트 (Day 26)

검색(Retrieval)과 생성(Generation)을 LangChain(LCEL)으로 연결하고, 출처·근거 검증과 FastAPI 서비스 통합까지 완성하는 Basic RAG 8단계 핵심 패턴 정리입니다.

---

## 1. 실습별 핵심 요약

| 실습 | 주제 | 핵심 내용 |
| :--- | :--- | :--- |
| **01** | RAG 흐름 (`01_rag_flow`) | 질문 입력부터 검색, Context 조립, LLM 생성, 검증까지 이어지는 Basic RAG 전체 파이프라인 구조 파악 |
| **02** | Hit과 Context (`02_hit_context`) | 검색 결과(Hit)에서 실제 Context에 포함할 문서를 선별하고 출처 번호(`[201]`)와 함께 문자열로 조립 |
| **03** | LangChain 객체 (`03_langchain_objects`) | `Document`, `PromptTemplate`, `Runnable` 등 LangChain 핵심 추상화 객체와 `.invoke()` 실행 원리 이해 |
| **04** | Document 어댑터 (`04_document_adapter`) | 기존 검색 Hit 딕셔너리를 LangChain 표준 `Document(page_content, metadata)` 구조로 변환하는 어댑터 구현 |
| **05** | Prompt와 모델 (`05_prompt_model`) | `ChatPromptTemplate`과 `ChatOpenAI`를 결합해 시스템 지시문·질문·Context를 구조화된 프롬프트로 구성 |
| **06** | Context Chain (`06_context_chain`) | LCEL(`|`) 파이프 연산자로 검색·Context 구성·프롬프트·모델 호출을 단일 `Runnable` 체인으로 연결 |
| **07** | 검증과 출처 확인 (`07_validation`) | `included_docs` 기준 허용 출처(`citation_id`) 집합을 추출하고, `receive_bundle`로 수신·파싱·자료형·출처 규칙을 순차 검증 |
| **08** | FastAPI RAG API (`08_rag_api`) | 완성된 RAG 체인과 검증 로직을 FastAPI 엔드포인트로 감싸 HTTP 요청·응답 서비스로 제공 |

---

## 2. 기억해야 할 5가지 핵심 원칙

1. **허용 출처는 검색 후보 전체가 아니라 실제 Context에 포함된 문서로 제한한다**
   - 검색 단계에서 조회된 전체 후보가 아니라, 실제로 프롬프트 Context에 들어간 `included_docs`의 `citation_id`만 허용 집합(`provided_ids`)으로 써야 Context에 없는 문서 인용(환각)을 차단할 수 있습니다.

2. **기계 검증(Validation) 통과와 원문 근거 일치(Grounding)는 다르다**
   - `receive_bundle`을 통과해 `accepted` 상태가 되었더라도 이는 JSON 형식·자료형·출처 ID 존재 여부만 검증한 것입니다.
   - 답변의 숫자·조건·예외가 실제 원문 내용과 일치하는지는 반드시 사람의 근거 대조(`human_review_required=True`)로 확인해야 합니다.

3. **수신 상태 → 파싱 → 자료형·업무 규칙 경계를 순서대로 검사한다**
   - `raw` 수신 오류(`provider_refusal`, `incomplete`)를 먼저 걸러내고, 그다음 파싱 오류(`parsing_error`), 마지막으로 스키마 및 허용 출처 규칙(`answer_validation_error`)을 검사해야 실패 원인을 정확히 분리할 수 있습니다.

4. **LCEL(`|`) 체인은 선언과 실행(`.invoke()`) 시점이 분리된다**
   - `prompt | model | parser`로 체인을 조립하는 시점에는 외부 API를 호출하지 않으며, `.invoke(input)`이 호출되는 시점에 전체 파이프라인이 순차 실행됩니다.

5. **어댑터 계층으로 검색 모듈과 LangChain 의존성을 분리한다**
   - 기존 pgvector 검색 결과(Hit dict)를 직접 모델 코드에 섞지 않고 `Document` 어댑터를 통해 변환하면, 검색 엔진이나 프레임워크가 바뀌어도 핵심 비즈니스 로직을 안전하게 유지할 수 있습니다.
