from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LEVEL_ROOT = HERE.parent
sys.path.insert(0, str(LEVEL_ROOT))  # 어느 작업 폴더에서 실행해도 common 패키지를 찾습니다.
from common.support import DATA, ToyTokenizer, context_budget, write_json

# 주의: 여기의 ToyTokenizer는 규칙 기반 학습용이며 실제 BERT 서브워드 출력과 다릅니다.
def main():
    texts = [item["content"] for item in DATA]
    tok = ToyTokenizer(texts + ["AI", "FastAPI와 PostgreSQL", "print(x) // code"])

    # TODO D20-02-B01: 제공된 지식 A/B/C 세 문장을 학습용 Token·Token ID로 변환하세요.
    # 입력·대상: 공통 A/B/C 문장을 쓰고 특수 토큰과 PAD를 구분합니다.
    # 완료 확인: outputs/token_report.json 의 tokens·ids·count·mask·budget 값을 확인합니다.
    # 주의: ToyTokenizer는 실제 서브워드 토크나이저가 아니며 임의 모델의 Token 수를 대표하지 않습니다.
    # BEGIN D20-02-B01
    # DATA의 세 문장(A, B, C)을 각각 인코딩하여 토큰, ID, 유효 토큰 수, 특수 토큰 수를 추출
    rows = []
    for item in DATA:
        record = tok.encode(item["content"])  # 문장을 토큰화 및 어휘 인덱스로 매핑
        rows.append({
            "id": item["id"],
            "text": item["content"],
            "tokens": record["tokens"],        # 토큰 목록 ([BOS], 단어들, [EOS])
            "ids": record["input_ids"],        # 어휘 사전 인덱스 목록
            "count": record["valid_length"],   # PAD를 제외한 유효 토큰 개수
            "special_count": 2,                # 이 ToyTokenizer의 특수 토큰 개수 ([BOS], [EOS])
        })
    # END D20-02-B01

    # TODO D20-02-B02: 길이가 다른 두 입력을 Padding하고 attention_mask의 0/1을 확인하세요.
    # 입력·대상: 공통 A/B/C 문장을 쓰고 특수 토큰과 PAD를 구분합니다.
    # 완료 확인: outputs/token_report.json 의 tokens·ids·count·mask·budget 값을 확인합니다.
    # 주의: ToyTokenizer는 실제 서브워드 토크나이저가 아니며 임의 모델의 Token 수를 대표하지 않습니다.
    # BEGIN D20-02-B02
    # 길이가 다른 두 입력을 받아 최대 길이에 맞춰 [PAD] 토큰을 채우고 attention_mask(유효=1, PAD=0) 생성
    batch = tok.batch(["AI", "FastAPI와 PostgreSQL"])
    # 패딩 후 배치의 모든 시퀀스는 동일한 input_ids 길이를 가져야 함
    assert len(batch[0]["input_ids"]) == len(batch[1]["input_ids"])
    # 각 시퀀스의 input_ids 길이와 attention_mask 길이는 항상 일치해야 함
    assert all(len(b["input_ids"]) == len(b["attention_mask"]) for b in batch)
    # END D20-02-B02

    # TODO D20-02-B03: PPT 문맥 예시(300+1200+2000+150, 출력 예약 850)의 합과 남는 예산을 계산하세요.
    # 입력·대상: 공통 A/B/C 문장을 쓰고 특수 토큰과 PAD를 구분합니다.
    # 완료 확인: outputs/token_report.json 의 tokens·ids·count·mask·budget 값을 확인합니다.
    # 주의: ToyTokenizer는 실제 서브워드 토크나이저가 아니며 임의 모델의 Token 수를 대표하지 않습니다.
    # BEGIN D20-02-B03
    # PPT 문맥 슬라이드 기준: 시스템(300) + 대화이력(1200) + 검색근거(2000) + 사용자입력(150) = 총 입력 3650 토큰
    parts = {"system": 300, "history": 1200, "evidence": 2000, "user": 150}
    # 총 Context Window 5000, 출력 예약 850 토큰 설정 -> 남는 예산(remaining) = 5000 - 3650 - 850 = 500 토큰
    budget = context_budget(5000, parts, 850)
    # END D20-02-B03
    trunc_cases = {}
    batch_report = []
    mixed_rows = []
    small_budget = None
    policy = "예산과 잘림의 차이를 설명"

    # TODO D20-02-B04: Token·Mask·문맥 예산 결과를 outputs/token_report.json에 저장하세요.
    # 입력·대상: 공통 A/B/C 문장을 쓰고 특수 토큰과 PAD를 구분합니다.
    # 완료 확인: outputs/token_report.json 의 tokens·ids·count·mask·budget 값을 확인합니다.
    # 주의: ToyTokenizer는 실제 서브워드 토크나이저가 아니며 임의 모델의 Token 수를 대표하지 않습니다.
    # BEGIN D20-02-B04
    result = {
        "tokenizer_kind": "교육용 regex·고정 어휘표 (사전학습 모델이 아님)",
        "records": rows,                 # 토큰화 및 ID 매핑 레코드
        "batch": batch,                  # 패딩 및 어텐션 마스크 배치 결과
        "budget": budget,                # Context Window 예산 및 잔여량
        "truncation": trunc_cases,
        "batch_report": batch_report,
        "language_comparison": mixed_rows,
        "overflow_budget": small_budget,
        "policy": policy,
    }
    write_json(HERE / "outputs" / "token_report.json", result)  # 결과를 파일에 저장
    print("[02]", [(x["id"], x["count"]) for x in rows], "remaining", budget["remaining"])
    # END D20-02-B04

if __name__=="__main__":
    main()

"""
[단계별 핵심 개념 및 해설]
1. D20-02-B01: 토큰화(Tokenization)와 특수 토큰(Special Tokens)
모델은 자연어 텍스트를 직접 연산할 수 없으므로, 문자열을 최소 의미 단위인 토큰으로 분할한 후 어휘 사전(Vocabulary)의 고유 정수 ID(input_ids)로 변환합니다.
본 실습의 토크나이저는 문장의 시작을 알리는 [BOS](Beginning of Sequence)와 끝을 알리는 [EOS](End of Sequence) 2개의 특수 토큰을 자동으로 전후에 삽입합니다.
따라서 원본 단어 개수에 특수 토큰 2개가 추가되어 A, B, C 문장의 총 토큰 수(valid_length)는 각각 8, 7, 9개가 됩니다.

2. D20-02-B02: 미니배치 패딩(Padding)과 어텐션 마스크(Attention Mask)
딥러닝 텐서 연산은 행렬(Matrix) 형태여야 하므로, 가변 길이의 문장들을 하나의 배치로 묶을 때는 배치 내 최장 길이에 맞추어 빈 공간에 의미 없는 [PAD](인덱스 0) 토큰을 채워 넣습니다.
이때 Self-Attention 연산 시 [PAD] 위치에 불필요한 가중치가 계산되지 않도록 마스킹 처리가 필요합니다:
실제 의미가 있는 토큰 위치: 1
패딩된 무의미한 토큰 위치: 0
어설션(assert)을 통해 배치의 모든 텐서 차원이 직사각형으로 일치하는지, 마스크의 차원이 입력 ID 차원과 동일한지 확인합니다.

3. D20-02-B03: Context Window 예산 관리 (Token Budgeting)
LLM 모델은 고정된 최대 컨텍스트 창 크기(Window Size, 본 예시: 5,000 토큰)를 가집니다.
프롬프트 엔지니어링 및 RAG 시스템 구축 시 다음 영역별 토큰 소비를 사전에 정량적으로 관리해야 응답 끊김이나 강제 잘림(Truncation)을 방지할 수 있습니다:
    system: 300
    history: 1,200
    evidence (RAG 검색 문서): 2,000
    user: 150
총 입력 토큰 합계 = 3,650 토큰
모델이 생성할 출력 공간으로 850 토큰을 예약(output_reserved)하면, 잔여 가용 토큰(remaining)은 정확히 5,000 - (3,650 + 850) = 500 토큰이 됩니다.
"""