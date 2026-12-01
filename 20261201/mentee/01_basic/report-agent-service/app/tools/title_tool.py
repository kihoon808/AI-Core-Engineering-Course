from typing import Annotated
from langchain.tools import tool
from langchain_core.tools import InjectedToolCallId
from app.schemas.agent import Category, K
from app.schemas.tools import Keyword, TitleToolInput
from app.tools.sql_common import execute_sql_tool


def make_title_search_tool(repo, scope, meter):
    @tool(args_schema=TitleToolInput)
    def search_by_title(keyword: Keyword, tool_call_id: Annotated[str, InjectedToolCallId],
                        category_code: Category | None = None, limit: K = 5) -> str:
        """사용자가 명시한 제목 포함 문자열을 검색한다. 최대 5건, report_id 오름차순. 의미 검색이나 본문 요약용이 아니다."""
        # 검증된 검색어, 범위 카테고리, 조회 상한(a['limit'])을 Repository에 전달해 제목 검색 실행
        return execute_sql_tool('search_by_title', {'keyword': keyword,
            'category_code': category_code, 'limit': limit}, tool_call_id, scope, meter,
            lambda a, cat: repo.search_by_title(a['keyword'], cat, a['limit']))
    search_by_title.handle_tool_error = True
    search_by_title.handle_validation_error = 'invalid_input'
    return search_by_title

"""
[코드 요약]
- 제목 포함 문자열로 보고서를 조회하는 search_by_title LangChain Tool을 생성합니다.
- execute_sql_tool을 통해 인자 검증, 카테고리 범위 제한, Meter 기록을 공통 처리합니다.
- Repository.search_by_title()에 keyword, category_code, limit를 전달해 최대 5건까지 조회합니다.
"""
