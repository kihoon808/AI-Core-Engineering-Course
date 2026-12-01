from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import Category
from app.schemas.tools import CountToolInput
from app.tools.sql_common import execute_sql_tool


def make_category_count_tool(repo, scope, meter):
    @tool(args_schema=CountToolInput)
    def count_reports_by_category(tool_call_id: Annotated[str, InjectedToolCallId],
                                  category_code: Category | None = None) -> str:
        """등록 보고서의 Category별 건수를 집계한다. 0건인 유형도 포함한다. API Category 범위를 따른다. Vector 수가 아니다."""
        # API 범위로 확정된 카테고리(cat)를 전달해 0건 포함 보고서 건수 집계
        return execute_sql_tool('count_reports_by_category', {'category_code': category_code},
                                tool_call_id, scope, meter,
                                lambda a, cat: repo.count_reports_by_category(cat))
    count_reports_by_category.handle_tool_error = True
    count_reports_by_category.handle_validation_error = 'invalid_input'
    return count_reports_by_category

"""
[코드 요약]
- 등록 보고서의 카테고리별 건수를 0건 포함해 집계하는 count_reports_by_category Tool을 생성합니다.
- execute_sql_tool을 통해 CountToolInput 검증, API Category 범위 제한, Meter 기록을 수행합니다.
- Repository.count_reports_by_category()에 확정된 category_code를 전달해 읽기 전용으로 집계합니다.
"""
