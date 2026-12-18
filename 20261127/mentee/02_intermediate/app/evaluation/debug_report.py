"""I-07/I-08: Rerank A/B 및 Gold Snapshot 변경 진단 리포트 모듈."""


def diagnose(record: dict) -> str:
    """평가 레코드의 상태와 Rerank 전후 Recall 변화를 진단 메시지로 반환한다."""
    if record.get('state') == 'dataset_changed':
        return 'Gold snapshot 변경'

    before_recall = float((record.get('before') or {}).get('recall') or 0.0)
    after_recall = float((record.get('after') or {}).get('recall') or 0.0)

    if before_recall == 0.0 and after_recall == 0.0:
        return 'Retrieval miss (후보 미검출)'
    if after_recall > before_recall:
        return 'Rerank 개선'
    if after_recall < before_recall:
        return 'Rerank 하락'
    return '동일 순위 유지'


"""
[코드 요약]
- diagnose는 dataset_changed 상태일 때 'Gold snapshot 변경'을 반환해 평가 기준 불일치를 알린다.
- Rerank 전후 Recall이 모두 0이면 Retrieval miss로 진단하고, 변화 방향에 따라 개선·하락·유지를 구분한다.
"""
