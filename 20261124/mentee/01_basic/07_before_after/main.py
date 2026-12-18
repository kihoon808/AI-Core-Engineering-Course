"""Day27 강의 실습. 실행은 역할 폴더에서 Python으로 실행합니다."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
ROLE_ROOT=next(p for p in HERE.parents if (p/'coursekit').is_dir())
sys.path.insert(0,str(ROLE_ROOT))


import argparse

from coursekit.workshops import STAGE_RUNNERS

from coursekit.io import save_report



# 동일 질문·문서·필터 조건에서 Baseline(before)과 Reranking(after)의 Top-2 관련 문서 포함 여부를 비교합니다.
def compare_rankings(before, after, gold):
    """고정한 관련 문서 ID를 Top-2에 포함했는지 확인합니다."""
    k = 2
    gold_set = set(gold)
    before_top_k = list(before[:k])
    after_top_k = list(after[:k])
    before_has_relevant = any(cid in gold_set for cid in before_top_k)
    after_has_relevant = any(cid in gold_set for cid in after_top_k)
    return {
        "k": k,
        "gold_ids": list(gold),
        "before_top_k": before_top_k,
        "after_top_k": after_top_k,
        "before_has_relevant": before_has_relevant,
        "after_has_relevant": after_has_relevant,
        "rank_changed": list(before) != list(after),
        "improved": (not before_has_relevant) and after_has_relevant,
    }


# 순위 변동만으로 성급하게 개선을 단정하지 않고, Top-k 포함 변화와 추가 검증 필요성을 함께 기록합니다.
def interpret_change(report):
    """순위가 바뀌어도 반드시 개선됐다는 결론을 내리지 않습니다."""
    return {
        "rank_changed": bool(report.get("rank_changed")),
        "top_k_improved": bool(report.get("improved")),
        "conclusion_ready": False,
        "caution": "순위가 바뀌었더라도 Top-k 포함 여부와 실제 답변 Grounding·Latency를 별도로 검증해야 개선으로 단정할 수 있습니다.",
    }


def main():
    parser=argparse.ArgumentParser(description='Day27 실습 07 · 07_before_after')
    parser.add_argument('--offline',action='store_true',help='교육용 고정 데이터·점수. 모델 품질 실측이 아닙니다.')
    args=parser.parse_args()
    # Day27: 일부 진단 실습 외에는 기본 실행이 실제 모델·DB·LLM 경로입니다.
    report=STAGE_RUNNERS[7](args.offline,[compare_rankings,interpret_change])
    path=save_report(HERE,'day27_07_'+('fixture' if args.offline else 'live')+'.json',report)
    print('실습 07 결과:', path)
    print('보고서를 확인하고 reports/review.md에 원문 대조·실행 모드를 기록하세요.')

if __name__=='__main__':main()

"""
Day27 실습 07 (07_before_after) 기본필수 구현 요약:
1. compare_rankings()는 동일한 질문·후보 조건에서 Baseline과 Reranking 결과의 Top-2 내 정답 문서(gold) 포함 여부를 비교합니다.
2. interpret_change()는 순위 변동만으로 개선을 단정하지 않고, Top-k 포함 여부 및 Grounding·Latency 추가 검증 필요성을 명시합니다.
3. STAGE_RUNNERS[7]을 통해 검색 및 재정렬 단계별 소요 시간(search_ms, rerank_ms)과 비교 결과를 JSON 리포트로 저장합니다.
"""
