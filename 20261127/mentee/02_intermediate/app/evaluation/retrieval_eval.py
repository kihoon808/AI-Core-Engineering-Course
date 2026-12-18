"""I-07: Intermediate 검색 평가 지표 (Recall@k, MRR) 계산 모듈."""


def scores(ranked_ids: list[int], gold_grades: dict[str, int], k: int) -> dict:
    """중복 제거된 상위 k개 후보에 대해 Recall@k와 Reciprocal Rank를 계산한다."""
    relevant = {int(rid) for rid, grade in (gold_grades or {}).items() if int(grade) > 0}
    if not relevant:
        # No-answer 질의 등 Gold 관련 문서가 없는 경우 N/A(None) 반환
        return {'recall': None, 'mrr': None}

    dedup_top_k = list(dict.fromkeys(int(x) for x in ranked_ids))[:k]
    hits = [rid for rid in dedup_top_k if rid in relevant]
    recall = len(hits) / len(relevant)

    mrr = 0.0
    for idx, rid in enumerate(dedup_top_k, start=1):
        if rid in relevant:
            mrr = 1.0 / idx
            break

    return {'recall': round(recall, 4), 'mrr': round(mrr, 4)}


"""
[코드 요약]
- scores는 Gold 관련 문서가 없으면 {'recall': None, 'mrr': None}을 반환해 No-answer를 집계에서 제외한다.
- 중복 ID를 제거한 상위 k개 결과에 대해 Recall@k와 첫 관련 문서 순위의 역수(RR)를 계산한다.
"""
