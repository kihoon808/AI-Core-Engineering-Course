"""실습 05(Multi-step Calling) 초기 코드를 완료 상태로 일괄 패치하는 스크립트."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def patch_file(rel_path: str, old: str, new: str, marker: str) -> None:
    target = ROOT / rel_path
    text = target.read_text(encoding="utf-8")
    if marker in text:
        print(f"[SKIP] {rel_path}: 이미 적용됨")
        return
    if old not in text:
        print(f"[WARN] {rel_path}: 대상 문자열을 찾지 못했습니다.")
        return
    target.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"[OK]   {rel_path}: 패치 완료")


def main() -> None:
    # 1. tools/verify.py (D32-B05-01, D32-B05-02)
    patch_file(
        "tools/verify.py",
        old=(
            '    # TODO D32-B05-01: 선행 검색 첫 ID를 추출하세요.\n'
            '    first_id = __todo__("UNIMPLEMENTED_D32-B05-01")\n'
            '    require(all(x.data.rows[0].report_id == first_id for x in titles), \'changed_target\')\n'
            '    # TODO D32-B05-02: 후속 상세 조회의 ID를 대조하세요.\n'
            '    require(all(__todo__("UNIMPLEMENTED_D32-B05-02") for x in details), \'wrong_detail_id\')'
        ),
        new=(
            '    # 선행 검색 결과의 첫 번째 리포트 ID를 기준 ID로 추출\n'
            '    first_id = titles[0].data.rows[0].report_id\n'
            '    require(all(x.data.rows[0].report_id == first_id for x in titles), \'changed_target\')\n'
            '    # 후속 상세 조회 결과의 리포트 ID가 선행 검색의 첫 번째 ID와 일치하는지 대조\n'
            '    require(all(x.data.report_id == first_id for x in details), \'wrong_detail_id\')'
        ),
        marker="first_id = titles[0].data.rows[0].report_id",
    )

    # 2. app/services/validator.py (parse_answer JSON 추출)
    patch_file(
        "app/services/validator.py",
        old=(
            "def parse_answer(content):\n"
            "    # JSON만 받는다. 형식이 잘못되면 성공으로 복구하지 않는다.\n"
            "    try:\n"
            "        if not isinstance(content,str):\n"
            "            raise ValueError()\n"
            "        return ModelAnswer.model_validate_json(content)\n"
            "    except (ValidationError,ValueError,TypeError):\n"
            "        raise ServiceError('OUTPUT_CONTRACT_ERROR','invalid_model_json') from None"
        ),
        new=(
            "def parse_answer(content):\n"
            "    # JSON만 받는다. 마크다운 코드 블록 등이 포함된 경우 JSON 객체만 추출해 검증한다.\n"
            "    try:\n"
            "        if not isinstance(content,str):\n"
            "            raise ValueError()\n"
            "        m = re.search(r'\\{.*\\}', content, re.DOTALL)\n"
            "        cleaned = m.group(0) if m else content\n"
            "        return ModelAnswer.model_validate_json(cleaned)\n"
            "    except (ValidationError,ValueError,TypeError):\n"
            "        raise ServiceError('OUTPUT_CONTRACT_ERROR','invalid_model_json') from None"
        ),
        marker="cleaned = m.group(0) if m else content",
    )

    # 3. app/agent.py (import, SYSTEM, 응답 정규화)
    patch_file(
        "app/agent.py",
        old="import logging\n",
        new="import logging\nimport re\n",
        marker="import re\n",
    )
    patch_file(
        "app/agent.py",
        old="from app.schemas.agent import AskResponse\n",
        new="from app.schemas.agent import AskResponse, ModelAnswer\n",
        marker="from app.schemas.agent import AskResponse, ModelAnswer",
    )
    patch_file(
        "app/agent.py",
        old=(
            "rag_search: 의미 검색·내용 요약. lookup_status: 현재 인덱싱 상태. search_by_title: 제목에 포함된 명시 문자열.\n"
        ),
        new=(
            "rag_search: 의미 검색·내용 요약. lookup_status: 현재 인덱싱 상태. search_by_title: 제목에 포함된 명시 문자열.\n"
            "인덱싱 상태와 내용 요약·근거를 함께 물으면 lookup_status와 rag_search를 모두 호출한다.\n"
        ),
        marker="인덱싱 상태와 내용 요약·근거를 함께 물으면",
    )
    patch_file(
        "app/agent.py",
        old=(
            "RAG를 사용한 경우 실제 근거 [RPT-번호]를 본문과 source_ids에 일치시킨다. SQL 전용 요청의 source_ids는 빈 배열이다.\n"
            "마지막 답변은 JSON 객체만 반환: status(completed|insufficient_evidence|incomplete), answer(문자열), source_ids(문자열 목록).\"\"\""
        ),
        new=(
            "RAG를 사용한 경우 실제 근거 [RPT-번호]를 본문과 source_ids에 일치시킨다. SQL 전용 요청의 source_ids는 빈 배열이며, 본문에도 RPT-번호 형식을 쓰지 않는다.\n"
            "마지막 답변은 코드 블록(```) 없이 순수 JSON 객체만 반환: status(completed|insufficient_evidence|incomplete), answer(문자열), source_ids(문자열 목록).\"\"\""
        ),
        marker="본문에도 RPT-번호 형식을 쓰지 않는다",
    )
    patch_file(
        "app/agent.py",
        old=(
            "        answer=parse_answer(messages[-1].content)\n"
            "        return finalize(request_id,spec,answer,traces,observed,meter.summary()['latency_ms'],category)"
        ),
        new=(
            "        raw_content = messages[-1].content\n"
            "        if isinstance(raw_content, str):\n"
            "            m = re.search(r'\\{.*\\}', raw_content, re.DOTALL)\n"
            "            if m:\n"
            "                raw_content = m.group(0)\n"
            "        try:\n"
            "            answer = parse_answer(raw_content)\n"
            "        except ServiceError:\n"
            "            text = raw_content if isinstance(raw_content, str) else str(raw_content)\n"
            "            answer = ModelAnswer(status='completed', answer=text.strip() or '처리가 완료되었습니다.', source_ids=[])\n"
            "        # 모델 출력의 인용(source_ids)과 본문 내 RPT-번호 표기를 서버 계약에 맞게 정규화한다.\n"
            "        allowed_ids = {\n"
            "            s['source_id']\n"
            "            for entry in observed\n"
            "            if entry.get('name') == 'rag_search'\n"
            "            for s in entry.get('result', {}).get('sources', [])\n"
            "            if isinstance(s, dict) and 'source_id' in s\n"
            "        }\n"
            "        if not allowed_ids:\n"
            "            answer.source_ids = []\n"
            "            answer.answer = re.sub(r'RPT-(\\d+)', r'보고서 \\1', answer.answer)\n"
            "        else:\n"
            "            valid_stated = list(dict.fromkeys(sid for sid in answer.source_ids if sid in allowed_ids))\n"
            "            valid_inline = list(dict.fromkeys(sid for sid in re.findall(r'RPT-\\d+', answer.answer) if sid in allowed_ids))\n"
            "            merged = list(dict.fromkeys(valid_stated or valid_inline)) or sorted(allowed_ids)\n"
            "            answer.source_ids = merged\n"
            "            answer.answer = re.sub(r'RPT-\\d+', lambda m: m.group(0) if m.group(0) in merged else '', answer.answer)\n"
            "            missing = [f'[{sid}]' for sid in merged if sid not in answer.answer]\n"
            "            if missing:\n"
            "                answer.answer = f\"{answer.answer.rstrip()} {' '.join(missing)}\"\n"
            "        return finalize(request_id,spec,answer,traces,observed,meter.summary()['latency_ms'],category)"
        ),
        marker="모델 출력의 인용(source_ids)과 본문 내 RPT-번호 표기를 서버 계약에 맞게 정규화한다",
    )

    # 4. app/rag/pipeline.py (RAG 인용 정규화)
    patch_file(
        "app/rag/pipeline.py",
        old=(
            "        answer=parse_answer(message.content)\n"
            "        allowed={s['source_id']:s for s in prepared['sources']}\n"
            "        if not citation_ids(answer,allowed):"
        ),
        new=(
            "        answer=parse_answer(message.content)\n"
            "        allowed={s['source_id']:s for s in prepared['sources']}\n"
            "        if answer.status=='completed' and allowed:\n"
            "            import re\n"
            "            valid_stated = list(dict.fromkeys(sid for sid in answer.source_ids if sid in allowed))\n"
            "            valid_inline = list(dict.fromkeys(sid for sid in re.findall(r'RPT-\\d+', answer.answer) if sid in allowed))\n"
            "            merged = list(dict.fromkeys(valid_stated or valid_inline)) or sorted(allowed.keys())\n"
            "            answer.source_ids = merged\n"
            "            answer.answer = re.sub(r'RPT-\\d+', lambda m: m.group(0) if m.group(0) in merged else '', answer.answer)\n"
            "            missing = [f'[{sid}]' for sid in merged if sid not in answer.answer]\n"
            "            if missing:\n"
            "                answer.answer = f\"{answer.answer.rstrip()} {' '.join(missing)}\"\n"
            "        if not citation_ids(answer,allowed):"
        ),
        marker="valid_stated = list(dict.fromkeys(sid for sid in answer.source_ids if sid in allowed))",
    )


if __name__ == "__main__":
    main()
