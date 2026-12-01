"""Day32 단계별 검증. 서버의 필수 안전 정책과 별도로 결과를 검사한다."""
from app.schemas.agent import AskResponse, RagResult, ModelAnswer
from app.services.validator import citation_ids
from tools.common import require

def sequential(out):
    # title 결과와 detail 결과의 호출 ID를 Trace에 연결한다.
    titles = [x for x in out.tool_results if x.tool == 'search_by_title' and x.data.status == 'found']
    details = [x for x in out.tool_results if x.tool == 'get_report_detail' and x.data.status == 'found']
    require(bool(titles) and bool(details), 'missing_dependency')
    # 선행 검색 결과의 첫 번째 리포트 ID를 기준 ID로 추출
    first_id = titles[0].data.rows[0].report_id
    require(all(x.data.rows[0].report_id == first_id for x in titles), 'changed_target')
    # 후속 상세 조회 결과의 리포트 ID가 선행 검색의 첫 번째 ID와 일치하는지 대조
    require(all(x.data.report_id == first_id for x in details), 'wrong_detail_id')
    positions = {t.tool_call_id:i for i,t in enumerate(out.tool_trace)}
    require(positions[titles[0].tool_call_id] < min(positions[d.tool_call_id] for d in details), 'trace_order')
    return first_id

def execution_budget(meter, settings):
    summary = meter.summary()
    # Tool 호출 예약 수가 설정된 max_tool_calls 상한 이하인지 검사
    require(summary['tool_calls'] <= settings.max_tool_calls, 'tool_budget')
    # Model 호출 예약 수가 설정된 max_model_calls 상한 이하인지 검사
    require(summary['model_calls'] <= settings.max_model_calls, 'model_budget')
    require(summary['usage_observed_calls'] <= summary['model_calls'], 'usage_contract')
    require(summary['latency_ms'] >= 0, 'latency_contract')
    return summary

def verify_answer(raw, required, rid=None):
    out = AskResponse.model_validate(raw)
    # HTTP 200과 별도로 Agent 업무가 completed 상태인지 검사
    require(out.status == 'completed', 'not_completed')
    found = {x.tool for x in out.tool_trace if x.status == 'found'}
    # 요청에 필요한 모든 Tool이 found 상태로 실행되었는지 검사
    require(required <= found and out.validation.required_tools_observed, 'required_tools')
    require({x.tool for x in out.tool_trace} <= required, 'unexpected_tool')
    ids = [x.source_id for x in out.sources]
    require(citation_ids(ModelAnswer(status=out.status, answer=out.answer, source_ids=ids), set(ids)), 'citation')
    require(all(x.source_id == f'RPT-{x.report_id}' for x in out.sources), 'source_identity')
    if 'rag_search' in required:
        require({x.report_id for x in out.sources} == {rid}, 'source_id')
    else:
        require(not out.sources, 'sql_sources')
    calls = {x.tool_call_id:(x.tool,x.status) for x in out.tool_trace}
    require(len(calls)==len(out.tool_trace), 'duplicate_trace')
    require({x.tool_call_id for x in out.tool_results} == {t.tool_call_id for t in out.tool_trace if t.tool != 'rag_search'}, 'sql_trace_coverage')
    require(out.validation.citations_match_context, 'citation_flag')
    require(len({x.tool_call_id for x in out.tool_results}) == len(out.tool_results), 'duplicate_sql_result')
    for item in out.tool_results:
        require(calls.get(item.tool_call_id)==(item.tool,item.data.status), 'sql_trace')
    if required == {'search_by_title','get_report_detail'}:
        sequential(out)
    return out

"""
[코드 요약]
- Day32 실습의 다단계 호출(sequential), 실행 예산(execution_budget), 최종 응답(verify_answer)을 검증합니다.
- tool_calls/model_calls 상한과 completed 상태, 필수 Tool 실행, 출처 인용 계약을 확인합니다.
"""
