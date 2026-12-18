from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LEVEL_ROOT = HERE.parent
sys.path.insert(0, str(LEVEL_ROOT))  # 어느 작업 폴더에서 실행해도 common 패키지를 찾습니다.
import math
import torch
import torch.nn.functional as F
from common.support import DATA, ToyTokenizer, attention, cosine, write_json, write_md

torch.manual_seed(42)
torch.set_num_threads(1)

# PPT 78~85장의 일일프로젝트. 앞선 계산을 재사용하는 통합 결과입니다.
# 이 코드는 실제 학습된 LLM이 아니며 예시 Token·Vector·Attention·Logit을 결합합니다.
def main():
    texts=[d["content"] for d in DATA]
    tokenizer=ToyTokenizer(texts)

    # TODO D20-08-B01: 공통 지식 A의 문장을 Token·ID로 분석하고 Token 수·Context 제한을 기록하세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B01
    # 1단계: 토큰화 - 원본 문장 A를 토큰화하고 최대 시퀀스 길이 제약(<= 12) 검증
    input_sentence = DATA[0]["content"]
    token_report = tokenizer.encode(input_sentence, max_length=12)
    assert token_report["valid_length"] <= 12
    # END D20-08-B01

    # TODO D20-08-B02: 교육용 벡터 A/B/C의 Cosine 표를 만들고 비슷한 방향을 찾아보세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B02
    # 2단계: 임베딩 및 유사도 - 교육용 2D 벡터 간 코사인 유사도(A-B, A-C) 계산
    coords = {"A": [1., 0.], "B": [.8, .2], "C": [-1., 0.]}
    cosine_table = {f"A_{k}": cosine(coords["A"], v) for k, v in coords.items() if k != "A"}
    # END D20-08-B02

    # TODO D20-08-B03: Q/K/V 3×2 Attention에 Causal Mask를 적용하고 행 합=1·미래 가중치=0을 확인하세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B03
    # 3단계: Self-Attention - Causal Mask를 적용하여 미래 토큰 참조 차단 및 확률 불변조건 검증
    q = torch.tensor([[1., 0.], [0., 1.], [1., 1.]])  # 교육용 Q/K/V 입력
    scores, weights, attn_out, mask = attention(q, q, q, causal=True)
    assert torch.allclose(weights.sum(dim=-1), torch.ones(3))
    assert torch.all(weights[mask] == 0)
    # END D20-08-B03

    # TODO D20-08-B04: Logit→Softmax→Greedy 다음 Token 선택 흐름을 구현하세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B04
    # 4단계: 디코딩 - Logit에 소프트맥스를 취해 확률 분포 계산 후 최대 확률 후보 토큰 Greedy 선택
    logits = torch.tensor([2., 1., 0.])
    probs = torch.softmax(logits, dim=0)
    selected = int(probs.argmax().item())
    next_token = ["출력A", "출력B", "출력C"][selected]
    # END D20-08-B04
    custom_lengths = []
    mask_diff = None
    platform_map = {"FastAPI": "요청·응답", "PostgreSQL": "원본 저장", "LLM": "Token 출력", "RAG": "외부 근거(후속)", "Agent": "도구 제어(후속)"}
    limitations = ["교육용 수치 예제는 실제 학습된 LLM과 다르다"]

    # TODO D20-08-B05: PPT의 네 단계와 플랫폼 연결 그림을 Markdown으로 완성하세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B05
    # 원페이지 종합 마크다운 요약 보고서 작성
    lines = [
        "# 일일프로젝트: 문장 하나가 LLM 출력이 되기까지", "",
        f"입력: {input_sentence}", "",
        f"- Token 및 Special Token 포함 입력 길이: {token_report['valid_length']}",
        f"- Token IDs: {token_report['input_ids']}",
        f"- 교육용 Cosine A-B / A-C: {cosine_table['A_B']:.4f} / {cosine_table['A_C']:.4f}",
        f"- Causal Mask Attention Row Sum: {weights.sum(dim=-1).tolist()}",
        f"- 다음 Token 예시 선택: {next_token}", "",
        "```mermaid", "flowchart LR",
        "  U[입력 문장] --> T[Token/ID] --> E[Embedding] --> A[Attention/Mask] --> L[Logit/Softmax] --> O[다음 Token]",
        "  R[후속 Retriever] -. 검색 근거 .-> T",
        "  DB[(원본 PostgreSQL)] -. 원본/메타데이터 .-> R",
        "  F[FastAPI] -. 입력/응답 .-> U",
        "```", "",
        "주의: 그림은 개념적 위치 표시이며 오늘 실제 RAG·Agent 서비스를 실행한 것이 아닙니다.",
    ]
    write_md(HERE / "outputs" / "one_page_summary.md", "\n".join(lines) + "\n")
    # END D20-08-B05

    # TODO D20-08-B06: Token·Cosine·Attention·Logit 검증 결과를 종합 JSON으로 저장하세요.
    # 입력·대상: 앞 실습의 ToyTokenizer·벡터·Attention·Logit 예시를 함께 사용합니다.
    # 완료 확인: outputs/daily_project.json과 one_page_summary.md의 네 단계가 일치해야 합니다.
    # 주의: 실제 LLM·RAG·Agent를 새로 구현했다고 보고하지 않습니다.
    # BEGIN D20-08-B06
    # 파이프라인 전체 수치 결과 직렬화
    write_json(HERE / "outputs" / "daily_project.json", {
        "source_data": DATA,
        "token": token_report,
        "cosine": cosine_table,
        "scores_shape": list(scores.shape),
        "attention_weights": weights.tolist(),
        "row_sums": weights.sum(dim=-1).tolist(),
        "causal_mask": mask.tolist(),
        "logits": logits.tolist(),
        "probabilities": probs.tolist(),
        "next_token_demo": next_token,
        "custom_token_lengths": custom_lengths,
        "masked_unmasked_l1": mask_diff,
        "platform": platform_map,
        "limitations": limitations,
        "scope": "교육용 독립 수치 계산; 실제 LLM/RAG/Agent 아님",
    })
    print("[08] daily_project.json + one_page_summary.md 생성 완료")
    # END D20-08-B06

if __name__=="__main__":
    main()
