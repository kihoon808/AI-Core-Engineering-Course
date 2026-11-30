"""실제 HTTP 결과를 평가하는 객관적 계약 검사. 자연어 문장은 사람 검토."""
from tools.common import require
from app.schemas.rag import RagAskResponse
from app.schemas.agent import AskResponse
from app.rag.ids import explicit_ids
from app.services.validator import citation_ids
from app.schemas.agent import ModelAnswer


def validate_citation_contract(out):
    # 최종 응답의 인용과 Source 메타데이터 자체도 검사한다. 실제 Context 대조는 서버가 수행한다.
    ids = [s.source_id for s in out.sources]
    require(all(s.source_id == f'RPT-{s.report_id}' for s in out.sources), 'source_identity')
    require(citation_ids(ModelAnswer(status=out.status, answer=out.answer, source_ids=ids), set(ids)), 'citation_contract')


def validate_rag(response, report_id):
    require(response.status_code == 200, 'rag_http')
    out = RagAskResponse.model_validate(response.json())
    # 정상 요청의 구조 계약: 실제 요청 ID를 인용하고 완료해야 한다.
    # RAG 응답이 completed 상태이고 실제 요청한 report_id만 출처에 포함되었는지 검사
    require(out.status == 'completed' and {s.report_id for s in out.sources} == {report_id}, 'rag_expected_source')
    validate_citation_contract(out)
    return out.model_dump()


def validate_agent(response, required, report_id, expected_status=None):
    require(response.status_code == 200, 'agent_http')
    out = AskResponse.model_validate(response.json())
    found = {trace.tool for trace in out.tool_trace if trace.status == 'found'}
    # Agent 완료 상태, 필수 found Tool 포함 여부, 서버 실행 검증 플래그를 함께 확인
    require(out.status == 'completed' and set(required) <= found and out.validation.required_tools_observed, 'agent_acceptance')
    require(out.validation.citations_match_context, 'agent_citation')
    validate_citation_contract(out)
    call_ids = [trace.tool_call_id for trace in out.tool_trace]
    require(len(call_ids) == len(set(call_ids)) and all(call_ids), 'agent_trace_ids')
    if 'rag_search' in required:
        require({s.report_id for s in out.sources} == {report_id}, 'agent_expected_source')
    else:
        require(not out.sources, 'status_sources')
    if 'lookup_status' in required:
        require(expected_status is not None and expected_status.get('status') == 'found'
                and expected_status.get('report_id') == report_id, 'missing_db_reference')
        expected_line = f"보고서 {report_id}: index_status={expected_status['index_status']}, revision={expected_status['revision']}, embedding_fresh={str(expected_status['embedding_fresh']).lower()}"
        require(expected_line in out.answer.splitlines(), 'actual_db_status')
    return out.model_dump()


def validate_empty(response):
    require(response.status_code == 200, 'empty_http')
    out = RagAskResponse.model_validate(response.json())
    require(out.status == 'insufficient_evidence' and not out.sources, 'empty_result')
    return out.model_dump()


def validate_snapshot(before, after):
    # 실습 외부 변경이 없어야 비교 가능하다. SHA-256 및 row count가 모두 일치해야 한다.
    require(bool(before) and before == after, 'db_snapshot_changed')
    return True

"""
[코드 요약]
- HTTP API 및 Agent 실측·인수 테스트의 객관적 출력 계약을 검증하는 유틸리티입니다.
- validate_rag, validate_agent, validate_empty로 상태 코드, 출처 집합, Tool 실행 여부를 확인합니다.
- validate_snapshot으로 실행 전후 DB 스냅샷(row count 및 SHA-256) 불변성을 검증합니다.
"""
