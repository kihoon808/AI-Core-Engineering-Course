from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
LEVEL_ROOT = HERE.parent
sys.path.insert(0, str(LEVEL_ROOT))  # 어느 작업 폴더에서 실행해도 common 패키지를 찾습니다.
import math
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common.support import write_json

torch.manual_seed(42)
torch.set_num_threads(1)

def main():
    q=torch.tensor([[1.,0.],[0.,1.],[1.,1.]])
    k,v=q.clone(),q.clone()

    # TODO D20-05-B01: Scaled Dot-Product Q@K.T/sqrt(d_k)로 (3,3) Score를 계산하세요.
    # 입력·대상: PPT Q/K/V 3×2 예제와 Bool Causal Mask를 사용합니다.
    # 완료 확인: outputs/attention_report.json의 masked weights=0, row_sums=1을 확인합니다.
    # 주의: Softmax 이전 scores와 이후 weights를 구분하고, 행=Query·열=Key로 표시합니다.
    # BEGIN D20-05-B01
    # Scaled Dot-Product Attention Score 계산: Q @ K^T / sqrt(d_k)
    scores = q @ k.T / math.sqrt(q.shape[-1])
    assert scores.shape == (3, 3)
    # END D20-05-B01

    # TODO D20-05-B02: 미래 Key를 차단하는 upper-triangle Causal Mask를 작성하세요.
    # 입력·대상: PPT Q/K/V 3×2 예제와 Bool Causal Mask를 사용합니다.
    # 완료 확인: outputs/attention_report.json의 masked weights=0, row_sums=1을 확인합니다.
    # 주의: Softmax 이전 scores와 이후 weights를 구분하고, 행=Query·열=Key로 표시합니다.
    # BEGIN D20-05-B02
    # 인과적 마스크(Causal Mask): 미래 시점의 Key를 보지 못하도록 대각선 위(상삼각)를 True로 마스킹
    mask = torch.triu(torch.ones(3, 3, dtype=torch.bool), diagonal=1)
    # 마스킹된 위치를 -inf로 채워 소프트맥스 계산 시 확률을 0으로 만듦
    masked_scores = scores.masked_fill(mask, float("-inf"))
    # END D20-05-B02

    # TODO D20-05-B03: Score를 Softmax Weight로 바꾸고 Mask된 칸=0, 행 합=1을 확인하세요.
    # 입력·대상: PPT Q/K/V 3×2 예제와 Bool Causal Mask를 사용합니다.
    # 완료 확인: outputs/attention_report.json의 masked weights=0, row_sums=1을 확인합니다.
    # 주의: Softmax 이전 scores와 이후 weights를 구분하고, 행=Query·열=Key로 표시합니다.
    # BEGIN D20-05-B03
    # 소프트맥스를 적용하여 각 행별 확률 분포(Attention Weights) 산출
    weights = torch.softmax(masked_scores, dim=-1)
    row_sums = weights.sum(dim=-1)  # 각 Query 행의 확률 합 (1.0이어야 함)
    assert torch.allclose(row_sums, torch.ones(3), atol=1e-6)
    # Causal Mask로 가려진 상삼각 영역의 가중치는 정확히 0이어야 함
    assert torch.all(weights[mask] == 0)
    # END D20-05-B03
    plain_weights=torch.empty(0)
    diff=None
    head_weights={}
    interpretation_limit=["Attention Weight만으로 모델의 최종 판단 전체를 설명할 수 없다"]

    # TODO D20-05-B04: Score·Causal Mask·Weight·행 합과 Output을 JSON으로 저장하세요.
    # 입력·대상: PPT Q/K/V 3×2 예제와 Bool Causal Mask를 사용합니다.
    # 완료 확인: outputs/attention_report.json의 masked weights=0, row_sums=1을 확인합니다.
    # 주의: Softmax 이전 scores와 이후 weights를 구분하고, 행=Query·열=Key로 표시합니다.
    # BEGIN D20-05-B04
    output = weights @ v  # 가중치와 Value의 행렬곱을 통해 최종 Context 벡터 계산
    report = {
        "scores": scores.tolist(),
        "causal_mask": mask.tolist(),
        "weights": weights.tolist(),
        "row_sums": row_sums.tolist(),
        "output": output.tolist(),
        "no_mask_weights": plain_weights.tolist(),
        "masked_vs_unmasked_l1": diff,
        "multi_head": head_weights,
        "limits": interpretation_limit,
    }
    write_json(HERE / "outputs" / "attention_report.json", report)
    print("[05]", weights.round(decimals=2).tolist(), "row_sums", row_sums.tolist())
    # END D20-05-B04

if __name__=="__main__":
    main()
