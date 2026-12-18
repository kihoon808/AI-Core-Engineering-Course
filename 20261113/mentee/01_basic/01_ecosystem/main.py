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
    # 각 계층의 핵심 책임을 정의 (DB는 영구 보관, LLM은 다음 토큰 추론, API는 요청 검증 및 라우팅)
    roles = { #LLM이 해야하는 직무(책임) 설정
        "FastAPI": "HTTP 요청을 검증하고 함수·응답을 연결한다",       # 클라이언트 요청 접수 및 검증, 라우팅
        "PostgreSQL": "원본 지식·분류를 관계형 테이블에 저장한다",  # 구조화된 원본 데이터 및 지식의 영구 저장소
        "LLM": "문맥과 입력을 바탕으로 다음 Token을 생성한다",           # 주어진 콘텍스트 기반 텍스트 생성 추론 엔진
        "Response": "호출한 Client에게 JSON 결과를 전달한다",      # 최종 직렬화된 결과 데이터를 클라이언트에게 반환
    }
    # END D20-01-B01

    # TODO D20-01-B02: 요청→API→데이터·LLM→응답 연결을 올바른 순서의 화살표로 표현하세요.
    # 입력·대상: FastAPI/DB/LLM의 역할과 실제 구현 범위를 혼동하지 않습니다.
    # 완료 확인: outputs/architecture.md 와 architecture.json을 확인합니다.
    # 주의: 그림의 RAG·Agent는 후속 수업의 개념이며 오늘 동작하지 않습니다.
    # BEGIN D20-01-B02
    # 서비스 아키텍처 흐름 정의: (출발 노드, 도착 노드, 전달 데이터/관계 설명)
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
    # 1. 모든 간선에서 출발/도착 노드를 추출하고 중복 제거 후 가나다/알파벳 순으로 정렬
    node_names = sorted({node for src, dst, _ in edges for node in (src, dst)})
    # 2. Mermaid 문법에서 사용할 각 노드별 고유 ID 매핑 (예: N0, N1, ...)
    node_id = {name: f"N{i}" for i, name in enumerate(node_names)}
    
    # 3. Mermaid 좌->우 방향 흐름도(flowchart LR) 작성
    lines = ["flowchart LR"]
    # 각 노드 정의 라인 (예: N0["Client"])
    lines += [f'  {node_id[name]}["{name}"]' for name in node_names]
    # 노드 간 연결 및 라벨 라인 (예: N0 -->|"HTTP 요청"| N1)
    lines += [f'  {node_id[src]} -->|"{label}"| {node_id[dst]}' for src, dst, label in edges]

    # 4. 아키텍처 다이어그램 마크다운 파일 저장
    md_content = "# AI 지식 플랫폼 개념도\n\n```mermaid\n" + "\n".join(lines) + "\n```\n"
    write_md(HERE / "outputs" / "architecture.md", md_content)

    # 5. 아키텍처 메타데이터 JSON 파일 저장
    json_content = {
        "roles": roles,
        "edges": [list(edge) for edge in edges],
        "responsibility": responsibility,
        "trust_boundary": trust_boundary,
    }
    write_json(HERE / "outputs" / "architecture.json", json_content)
    # END D20-01-B03
    print("[01] architecture.md / architecture.json 생성 완료")

if __name__=="__main__":
    main()
