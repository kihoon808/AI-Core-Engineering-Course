from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LEVEL_ROOT = HERE.parent
sys.path.insert(0, str(LEVEL_ROOT))  # 어느 작업 폴더에서 실행해도 common 패키지를 찾습니다.
from common.support import write_json, write_md

# 강의 PPT 15장: 개념도에 실제 구현한 것과 향후 구현할 것을 구분합니다.
# LLM을 실제 호출하지 않습니다. diagram.md는 그림을 그리는 Mermaid 텍스트입니다.
def main():

    # TODO D20-01-B01: FastAPI·PostgreSQL·LLM·응답의 역할 네 가지를 짧은 문장으로 작성하세요.
    # 입력·대상: FastAPI/DB/LLM의 역할과 실제 구현 범위를 혼동하지 않습니다.
    # 완료 확인: outputs/architecture.md 와 architecture.json을 확인합니다.
    # 주의: 그림의 RAG·Agent는 후속 수업의 개념이며 오늘 동작하지 않습니다.
    # BEGIN D20-01-B01
    roles = {
        "FastAPI": "HTTP 요청을 검증하고 함수·응답을 연결한다",
        "PostgreSQL": "원본 지식·분류를 관계형 테이블에 저장한다",
        "LLM": "문맥과 입력을 바탕으로 다음 Token을 생성한다",
        "Response": "호출한 Client에게 JSON 결과를 전달한다",
    }
    # END D20-01-B01

    # TODO D20-01-B02: 요청→API→데이터·LLM→응답 연결을 올바른 순서의 화살표로 표현하세요.
    # 입력·대상: FastAPI/DB/LLM의 역할과 실제 구현 범위를 혼동하지 않습니다.
    # 완료 확인: outputs/architecture.md 와 architecture.json을 확인합니다.
    # 주의: 그림의 RAG·Agent는 후속 수업의 개념이며 오늘 동작하지 않습니다.
    # BEGIN D20-01-B02
    edges = [
        ("Client", "FastAPI", "HTTP 요청"),
        ("FastAPI", "PostgreSQL", "원본 지식 조회·수정"),
        ("PostgreSQL", "FastAPI", "원본 데이터"),
        ("FastAPI", "LLM", "입력·문맥(후속 구현)"),
        ("LLM", "Response", "생성 결과(후속 구현)"),
        ("Response", "Client", "JSON"),
    ]
    # END D20-01-B02
    responsibility = {"storage":"DB는 원본 저장", "generation":"LLM은 언어 생성"}
    trust_boundary = {"scope":"후속 구현 개념도"}

    # TODO D20-01-B03: 완성한 연결 관계를 Mermaid 그림과 JSON 요약으로 저장하세요.
    # 입력·대상: FastAPI/DB/LLM의 역할과 실제 구현 범위를 혼동하지 않습니다.
    # 완료 확인: outputs/architecture.md 와 architecture.json을 확인합니다.
    # 주의: 그림의 RAG·Agent는 후속 수업의 개념이며 오늘 동작하지 않습니다.
    # BEGIN D20-01-B03
    # 시작·도착 노드 목록 추출 및 정렬
    node_names = sorted({node for src, dst, _ in edges for node in (src, dst)})
    # 각 노드별 Mermaid ID 매핑
    node_id = {name: f"N{i}" for i, name in enumerate(node_names)}
    # Mermaid 그래프 선언 및 노드/간선 정의
    lines = ["flowchart LR"]
    lines += [f'  {node_id[name]}["{name}"]' for name in node_names]
    lines += [f'  {node_id[src]} -->|"{label}"| {node_id[dst]}' for src, dst, label in edges]
    # 결과 파일 저장
    write_md(HERE / "outputs" / "architecture.md", "# AI 지식 플랫폼 개념도\n\n```mermaid\n" + "\n".join(lines) + "\n```\n")
    write_json(HERE / "outputs" / "architecture.json", {
        "roles": roles,
        "edges": [list(x) for x in edges],
        "responsibility": responsibility,
        "trust_boundary": trust_boundary,
    })
    # END D20-01-B03
    print("[01] architecture.md / architecture.json 생성 완료")

if __name__=="__main__":
    main()
