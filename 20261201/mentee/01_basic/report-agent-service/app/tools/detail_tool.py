from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import ReportId
from app.schemas.tools import DetailToolInput
from app.tools.sql_common import execute_sql_tool


def make_report_detail_tool(repo, scope, meter):
    @tool(args_schema=DetailToolInput)
    def get_report_detail(report_id: ReportId, tool_call_id: Annotated[str, InjectedToolCallId]) -> str:
        """사용자가 지정하거나 제목 검색 결과로 확인한 보고서 ID의 상세 정보와 본문 preview(최대 3000자)를 조회한다. 요약이 아니다."""
        # 검증된 report_id(a['report_id'])와 범위 카테고리를 전달해 보고서 상세 및 본문 preview 조회
        return execute_sql_tool('get_report_detail', {'report_id': report_id}, tool_call_id,
                                scope, meter, lambda a, cat: repo.get_report_detail(a['report_id'], cat))
    get_report_detail.handle_tool_error = True
    get_report_detail.handle_validation_error = 'invalid_input'
    return get_report_detail

"""
[코드 요약]
- 특정 report_id의 메타데이터와 본문 preview(최대 3000자)를 조회하는 get_report_detail Tool을 생성합니다.
- execute_sql_tool을 통해 DetailToolInput 검증, 카테고리 범위 제한, Meter 기록을 수행합니다.
- Repository.get_report_detail()에 report_id와 category_code를 전달해 읽기 전용으로 조회합니다.
"""
