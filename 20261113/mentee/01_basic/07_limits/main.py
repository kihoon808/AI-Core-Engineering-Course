from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LEVEL_ROOT = HERE.parent
sys.path.insert(0, str(LEVEL_ROOT))  # 어느 작업 폴더에서 실행해도 common 패키지를 찾습니다.
from common.support import write_json, write_md

# 세 예시는 수업용으로 사람이 미리 설계한 사례입니다. 실제 자동 사실성 검사기가 아닙니다.
CASES = [
    {"id":"F01","question":"파일을 어디에 보관하나요?",
     "source":"실습 파일은 개인 폴더에 보관합니다.",
     "answer":"실습 파일은 공용 서버 폴더에 보관합니다.","sources":["K01"]},
    {"id":"F02","question":"서버는 어디에서 실행하나요?",
     "source":"프로젝트 폴더에서 서버를 실행합니다.",
     "answer":"프로젝트 폴더에서 서버를 실행합니다."},
    {"id":"F03","question":"질문할 때 무엇을 함께 적나요?",
     "source":"오류 메시지와 시도한 작업을 함께 적습니다.",
     "answer":"오류 메시지와 시도한 작업을 함께 적습니다.","sources":[]},
]

def main():

    # TODO D20-07-B01: 3개 답변에서 정해 둔 형태·근거·사실 불일치를 분류하세요.
    # 입력·대상: 제공된 F01/F02/F03 사례만 대상으로 분류합니다.
    # 완료 확인: outputs/review.json, review.md에서 사실 불일치/형식 누락/근거 누락을 확인합니다.
    # 주의: 사전 설계된 규칙 기반 점검이며 실제 생성형 AI의 진위 판정기가 아닙니다.
    # BEGIN D20-07-B01
    # 사전 정의된 검증 규칙에 따라 답변 오류 유형 분류
    issues = []
    for case in CASES:
        if "sources" not in case:
            kind = "format"  # 필수 필드 sources가 누락된 형식 오류
        elif not case["sources"]:
            kind = "evidence"  # 출처 목록이 비어 있는 근거 결여 오류
        elif case["answer"] != case["source"]:
            kind = "factual_mismatch"  # 정답 원본과 주장이 일치하지 않는 사실 불일치
        else:
            kind = "ok"
        issues.append({"id": case["id"], "kind": kind})
    # END D20-07-B01

    # TODO D20-07-B02: 사실성·형식·근거 검증을 서로 다른 검사라고 설명하세요.
    # 입력·대상: 제공된 F01/F02/F03 사례만 대상으로 분류합니다.
    # 완료 확인: outputs/review.json, review.md에서 사실 불일치/형식 누락/근거 누락을 확인합니다.
    # 주의: 사전 설계된 규칙 기반 점검이며 실제 생성형 AI의 진위 판정기가 아닙니다.
    # BEGIN D20-07-B02
    explanations = {
        "format": "JSON/응답에 필수 필드가 존재하는지 보는 구조 검증",
        "evidence": "인용·출처 정보가 있는지와 적절한 근거인지 구분",
        "factual_mismatch": "주장과 승인된 정답/원본이 모순되는지 사람·검증 규칙으로 확인",
    }
    # END D20-07-B02
    mitigation={}
    additional_checks=[]
    agent_case={}
    trust_rules=[]

    # TODO D20-07-B03: 검증 결과와 향후 후속 수업 연결을 review.json 및 review.md로 저장하세요.
    # 입력·대상: 제공된 F01/F02/F03 사례만 대상으로 분류합니다.
    # 완료 확인: outputs/review.json, review.md에서 사실 불일치/형식 누락/근거 누락을 확인합니다.
    # 주의: 사전 설계된 규칙 기반 점검이며 실제 생성형 AI의 진위 판정기가 아닙니다.
    # BEGIN D20-07-B03
    report = {
        "classification": issues,
        "definitions": explanations,
        "mitigation": mitigation,
        "checks": additional_checks,
        "agent_case": agent_case,
        "trust_rules": trust_rules,
        "disclaimer": "예상 문제 유형을 분류한 수업용 규칙이며 실제 LLM 사실성 자동 판정이 아님",
    }
    write_json(HERE / "outputs" / "review.json", report)
    lines = [
        "# LLM 답변 실패·검증 결과",
        "",
        "이 결과는 사전 정의된 수업용 예시를 사용했습니다.",
        "",
    ]
    lines += [f"- {row['id']}: {row['kind']}" for row in issues]
    lines += [
        "",
        "## 플랫폼 연결",
        "FastAPI: 입력·출력 계약 / PostgreSQL: 원본 / RAG: 검색 근거 / Agent: 도구 권한(후속)",
    ]
    write_md(HERE / "outputs" / "review.md", "\n".join(lines) + "\n")
    print("[07]", [(r["id"], r["kind"]) for r in issues])
    # END D20-07-B03

if __name__=="__main__":
    main()
