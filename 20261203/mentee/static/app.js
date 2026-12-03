const API_BASE = "/api/v1/reports";

// reports.py의 DETAILS 및 필드 제약과 1:1 매칭
const CATEGORY_CONFIG = {
  EXPERIMENT: {
    label: "실험 (EXPERIMENT)",
    fields: [
      { key: "experiment_date", label: "실험일자 (YYYY-MM-DD)", type: "date", required: true },
      { key: "hypothesis", label: "가설", type: "textarea", required: true },
      { key: "result_summary", label: "결과 요약", type: "textarea", required: true },
    ],
  },
  DAILY_WORK: {
    label: "일일업무 (DAILY_WORK)",
    fields: [
      { key: "work_date", label: "업무일자 (YYYY-MM-DD)", type: "date", required: true },
      { key: "progress", label: "진행상황", type: "textarea", required: true },
      { key: "blockers", label: "장애요인 (선택)", type: "textarea", required: false },
    ],
  },
  RESEARCH_PLAN: {
    label: "연구계획 (RESEARCH_PLAN)",
    fields: [
      { key: "research_goal", label: "연구 목표", type: "textarea", required: true },
      { key: "methodology", label: "방법론", type: "textarea", required: true },
      { key: "target_date", label: "목표일자 (YYYY-MM-DD)", type: "date", required: true },
    ],
  },
  DATA_PROCESSING: {
    label: "데이터처리 (DATA_PROCESSING)",
    fields: [
      { key: "dataset_name", label: "데이터셋명", type: "text", required: true },
      { key: "processing_steps", label: "처리 단계", type: "textarea", required: true },
      { key: "quality_notes", label: "품질 메모 (선택)", type: "textarea", required: false },
    ],
  },
  PROMPT: {
    label: "프롬프트 (PROMPT)",
    fields: [
      { key: "purpose", label: "목적", type: "text", required: true },
      { key: "prompt_text", label: "프롬프트 본문", type: "textarea", required: true },
    ],
  },
  MEETING: {
    label: "회의록 (MEETING)",
    fields: [
      {
        key: "meeting_at",
        label: "회의 일시 (ISO 타임존 포함)",
        type: "text",
        required: true,
        placeholder: "예: 2026-12-03T10:00:00+09:00",
      },
      { key: "attendees", label: "참석자", type: "text", required: true },
      { key: "decisions", label: "결정 사항", type: "textarea", required: true },
    ],
  },
};

const state = {
  page: 1,
  pageSize: 10,
  total: 0,
  categoryCode: "",
  keyword: "",
  selectedReport: null,
  isBusy: false,
};

const els = {
  summaryBar: document.getElementById("summary-bar"),
  searchForm: document.getElementById("search-form"),
  filterCategory: document.getElementById("filter-category"),
  filterKeyword: document.getElementById("filter-keyword"),
  btnReset: document.getElementById("btn-reset"),
  btnNewReport: document.getElementById("btn-new-report"),
  listMeta: document.getElementById("list-meta"),
  listStatus: document.getElementById("list-status"),
  reportTbody: document.getElementById("report-tbody"),
  btnPrevPage: document.getElementById("btn-prev-page"),
  btnNextPage: document.getElementById("btn-next-page"),
  pageInfo: document.getElementById("page-info"),
  formTitle: document.getElementById("form-title"),
  detailBadge: document.getElementById("detail-badge"),
  feedbackBanner: document.getElementById("feedback-banner"),
  reportForm: document.getElementById("report-form"),
  fieldCategory: document.getElementById("field-category"),
  fieldAuthor: document.getElementById("field-author"),
  fieldTitle: document.getElementById("field-title"),
  fieldOverview: document.getElementById("field-overview"),
  fieldContent: document.getElementById("field-content"),
  detailsContainer: document.getElementById("details-container"),
  readonlyNotice: document.getElementById("readonly-notice"),
  btnSubmit: document.getElementById("btn-submit"),
  btnDelete: document.getElementById("btn-delete"),
  btnReloadDetail: document.getElementById("btn-reload-detail"),
};

// 서버 오류 응답(ServiceError 또는 FastAPI 422 detail)을 읽기 쉬운 문자열로 변환
function extractErrorMessage(status, data) {
  if (data && data.error) {
    const code = data.error.code ? `[${data.error.code}] ` : "";
    const reason =
      data.error.details && data.error.details.reason ? ` (${data.error.details.reason})` : "";
    return `HTTP ${status} ${code}${data.error.message || "요청 실패"}${reason}`;
  }
  if (data && Array.isArray(data.detail)) {
    const msgs = data.detail.map((d) => {
      const loc = Array.isArray(d.loc) ? d.loc.slice(1).join(".") : "";
      return loc ? `${loc}: ${d.msg}` : d.msg;
    });
    return `HTTP ${status} 입력값 검증 오류 - ${msgs.join("; ")}`;
  }
  if (data && typeof data.detail === "string") {
    return `HTTP ${status} ${data.detail}`;
  }
  return `HTTP ${status} 요청 처리에 실패했습니다.`;
}

async function requestJson(url, options = {}) {
  const response = await fetch(url, options);
  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }
  if (!response.ok) {
    const err = new Error(extractErrorMessage(response.status, data));
    err.status = response.status;
    err.data = data;
    throw err;
  }
  return { status: response.status, data };
}

function showFeedback(type, message) {
  els.feedbackBanner.className = `feedback ${type}`;
  els.feedbackBanner.textContent = message;
  els.feedbackBanner.classList.remove("hidden");
}

function clearFeedback() {
  els.feedbackBanner.className = "feedback hidden";
  els.feedbackBanner.textContent = "";
}

function setBusy(busy) {
  state.isBusy = busy;
  els.btnSubmit.disabled = busy || (state.selectedReport && !state.selectedReport.editable);
  els.btnDelete.disabled = busy || (state.selectedReport && !state.selectedReport.editable);
  els.btnReloadDetail.disabled = busy;
  els.btnNewReport.disabled = busy;
}

function initCategorySelects() {
  Object.entries(CATEGORY_CONFIG).forEach(([code, cfg]) => {
    const filterOpt = document.createElement("option");
    filterOpt.value = code;
    filterOpt.textContent = cfg.label;
    els.filterCategory.appendChild(filterOpt);

    const formOpt = document.createElement("option");
    formOpt.value = code;
    formOpt.textContent = cfg.label;
    els.fieldCategory.appendChild(formOpt);
  });
  els.fieldCategory.value = "DAILY_WORK";
}

function renderDetailInputs(categoryCode, values = {}, disabled = false) {
  const cfg = CATEGORY_CONFIG[categoryCode];
  els.detailsContainer.innerHTML = "";
  if (!cfg) return;

  cfg.fields.forEach((field) => {
    const group = document.createElement("div");
    group.className = "form-group";

    const label = document.createElement("label");
    label.htmlFor = `detail-${field.key}`;
    label.textContent = field.required ? `${field.label} *` : field.label;

    const input =
      field.type === "textarea"
        ? document.createElement("textarea")
        : document.createElement("input");
    if (field.type !== "textarea") {
      input.type = field.type;
    } else {
      input.rows = 2;
    }

    input.id = `detail-${field.key}`;
    input.dataset.detailKey = field.key;
    input.required = field.required;
    input.disabled = disabled;
    if (field.placeholder) {
      input.placeholder = field.placeholder;
    }
    input.value = values[field.key] ?? "";

    group.appendChild(label);
    group.appendChild(input);
    els.detailsContainer.appendChild(group);
  });
}

function switchToCreateMode() {
  state.selectedReport = null;
  clearFeedback();
  els.formTitle.textContent = "신규 보고서 등록";
  els.detailBadge.className = "badge badge-new";
  els.detailBadge.textContent = "NEW";

  els.fieldCategory.disabled = false;
  els.fieldCategory.value = state.categoryCode || "DAILY_WORK";
  els.fieldAuthor.disabled = false;
  els.fieldTitle.disabled = false;
  els.fieldOverview.disabled = false;
  els.fieldContent.disabled = false;

  els.reportForm.reset();
  els.fieldCategory.value = state.categoryCode || "DAILY_WORK";
  renderDetailInputs(els.fieldCategory.value, {}, false);

  els.readonlyNotice.classList.add("hidden");
  els.btnSubmit.textContent = "등록";
  els.btnSubmit.disabled = false;
  els.btnDelete.classList.add("hidden");
  els.btnReloadDetail.classList.add("hidden");

  highlightSelectedRow(null);
}

function populateDetailForm(report) {
  state.selectedReport = report;
  const editable = Boolean(report.editable);

  els.formTitle.textContent = `보고서 상세 · ID #${report.report_id}`;
  els.detailBadge.className = editable ? "badge badge-edit" : "badge badge-readonly";
  els.detailBadge.textContent = editable
    ? `rev ${report.revision} · 편집 가능`
    : `rev ${report.revision} · 조회 전용`;

  // 등록 이후 category_code 변경 불가
  els.fieldCategory.value = report.category_code;
  els.fieldCategory.disabled = true;

  els.fieldAuthor.value = report.author || "";
  els.fieldTitle.value = report.title || "";
  els.fieldOverview.value = report.overview || "";
  els.fieldContent.value = report.content || "";

  els.fieldAuthor.disabled = !editable;
  els.fieldTitle.disabled = !editable;
  els.fieldOverview.disabled = !editable;
  els.fieldContent.disabled = !editable;

  renderDetailInputs(report.category_code, report.details || {}, !editable);

  els.readonlyNotice.classList.toggle("hidden", editable);
  els.btnSubmit.textContent = "수정 저장";
  els.btnSubmit.disabled = !editable;
  els.btnDelete.classList.remove("hidden");
  els.btnDelete.disabled = !editable;
  els.btnReloadDetail.classList.remove("hidden");

  highlightSelectedRow(report.report_id);
}

function highlightSelectedRow(reportId) {
  els.reportTbody.querySelectorAll("tr").forEach((tr) => {
    const rowId = Number(tr.dataset.reportId);
    tr.classList.toggle("selected", reportId !== null && rowId === reportId);
  });
}

async function loadSummary() {
  try {
    const { data } = await requestJson(`${API_BASE}/summary`);
    els.summaryBar.innerHTML = "";

    const allChip = document.createElement("button");
    allChip.type = "button";
    allChip.className = `summary-chip ${state.categoryCode === "" ? "active" : ""}`;
    const totalCount = data.rows.reduce((acc, r) => acc + r.report_count, 0);
    allChip.textContent = `전체 (${totalCount})`;
    allChip.addEventListener("click", () => {
      state.categoryCode = "";
      state.page = 1;
      els.filterCategory.value = "";
      loadList();
      loadSummary();
    });
    els.summaryBar.appendChild(allChip);

    data.rows.forEach((row) => {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.className = `summary-chip ${state.categoryCode === row.category_code ? "active" : ""}`;
      chip.textContent = `${row.category_code} (${row.report_count})`;
      chip.addEventListener("click", () => {
        state.categoryCode = row.category_code;
        state.page = 1;
        els.filterCategory.value = row.category_code;
        loadList();
        loadSummary();
      });
      els.summaryBar.appendChild(chip);
    });
  } catch (err) {
    els.summaryBar.innerHTML = `<span class="muted">요약 조회 실패: ${err.message}</span>`;
  }
}

async function loadList() {
  els.listStatus.classList.add("hidden");
  const params = new URLSearchParams({
    page: String(state.page),
    page_size: String(state.pageSize),
  });
  if (state.categoryCode) params.set("category_code", state.categoryCode);
  if (state.keyword) params.set("keyword", state.keyword);

  try {
    const { data } = await requestJson(`${API_BASE}?${params.toString()}`);
    state.total = data.total;
    els.listMeta.textContent = `총 ${data.total}건`;

    const totalPages = Math.max(1, Math.ceil(data.total / state.pageSize));
    els.pageInfo.textContent = `${data.page} / ${totalPages} 페이지`;
    els.btnPrevPage.disabled = data.page <= 1;
    els.btnNextPage.disabled = data.page >= totalPages;

    els.reportTbody.innerHTML = "";
    if (data.rows.length === 0) {
      els.reportTbody.innerHTML =
        '<tr><td colspan="5" class="empty-cell">조회된 보고서가 없습니다.</td></tr>';
      return;
    }

    data.rows.forEach((row) => {
      const tr = document.createElement("tr");
      tr.dataset.reportId = String(row.report_id);
      if (state.selectedReport && state.selectedReport.report_id === row.report_id) {
        tr.classList.add("selected");
      }

      tr.innerHTML = `
        <td>${row.report_id}</td>
        <td>${row.category_code}</td>
        <td></td>
        <td>${row.revision}</td>
        <td>${row.editable ? "가능" : "전용"}</td>
      `;
      tr.children[2].textContent = row.title;
      tr.addEventListener("click", () => loadDetail(row.report_id));
      els.reportTbody.appendChild(tr);
    });
  } catch (err) {
    els.listStatus.textContent = err.message;
    els.listStatus.classList.remove("hidden");
  }
}

async function loadDetail(reportId, preserveBanner = false) {
  if (!preserveBanner) clearFeedback();
  try {
    const { status, data } = await requestJson(`${API_BASE}/${reportId}`);
    populateDetailForm(data);
    if (!preserveBanner) {
      showFeedback("success", `HTTP ${status} · 보고서 #${data.report_id} 조회 완료 (revision ${data.revision})`);
    }
  } catch (err) {
    showFeedback("error", err.message);
  }
}

// 클라이언트 사전 검증: 필수값 누락, overview 최소 길이, 날짜/타임존 형식 확인
function collectAndValidatePayload() {
  const category_code = els.fieldCategory.value;
  const title = els.fieldTitle.value.trim();
  const author = els.fieldAuthor.value.trim();
  const overview = els.fieldOverview.value.trim();
  const content = els.fieldContent.value.trim();

  if (!category_code || !CATEGORY_CONFIG[category_code]) {
    throw new Error("유효한 보고서 유형을 선택해 주세요.");
  }
  if (!title || !author || !content) {
    throw new Error("제목, 작성자, 본문은 필수 입력 항목입니다.");
  }
  if (overview.length < 10) {
    throw new Error("개요(overview)는 공백 제외 최소 10자 이상 입력해야 합니다.");
  }

  const details = {};
  for (const field of CATEGORY_CONFIG[category_code].fields) {
    const input = els.detailsContainer.querySelector(`[data-detail-key="${field.key}"]`);
    const val = input ? input.value.trim() : "";
    if (field.required && !val) {
      throw new Error(`세부 항목 '${field.label}'은 필수입니다.`);
    }
    if (field.type === "date" && !/^\d{4}-\d{2}-\d{2}$/.test(val)) {
      throw new Error(`'${field.label}'은 YYYY-MM-DD 형식이어야 합니다.`);
    }
    if (field.key === "meeting_at" && !/(Z|[+-]\d{2}:\d{2})$/.test(val)) {
      throw new Error("회의 일시(meeting_at)에는 타임존(예: +09:00 또는 Z)이 포함되어야 합니다.");
    }
    details[field.key] = val;
  }

  return { category_code, title, author, overview, content, details };
}

async function handleSubmit(event) {
  event.preventDefault();
  if (state.isBusy) return;
  clearFeedback();

  let payload;
  try {
    payload = collectAndValidatePayload();
  } catch (validationErr) {
    showFeedback("error", `입력 검증 실패: ${validationErr.message}`);
    return;
  }

  const isUpdate = Boolean(state.selectedReport);
  if (isUpdate && !state.selectedReport.editable) {
    showFeedback("error", "조회 전용(editable=false) 보고서는 수정할 수 없습니다.");
    return;
  }

  setBusy(true);
  try {
    if (isUpdate) {
      const updateBody = {
        ...payload,
        revision: state.selectedReport.revision,
      };
      const { status, data } = await requestJson(`${API_BASE}/${state.selectedReport.report_id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(updateBody),
      });
      populateDetailForm(data);
      showFeedback(
        "success",
        `HTTP ${status} · 보고서 #${data.report_id} 수정 완료 (revision ${data.revision})`
      );
    } else {
      const { status, data } = await requestJson(API_BASE, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      populateDetailForm(data);
      showFeedback(
        "success",
        `HTTP ${status} · 보고서 #${data.report_id} 등록 완료 (revision ${data.revision})`
      );
    }
    await Promise.all([loadList(), loadSummary()]);
  } catch (err) {
    showFeedback("error", err.message);
  } finally {
    setBusy(false);
  }
}

async function handleDelete() {
  if (state.isBusy || !state.selectedReport) return;
  if (!state.selectedReport.editable) {
    showFeedback("error", "조회 전용(editable=false) 보고서는 삭제할 수 없습니다.");
    return;
  }

  const { report_id, revision } = state.selectedReport;
  setBusy(true);
  clearFeedback();

  try {
    const { status, data } = await requestJson(
      `${API_BASE}/${report_id}?revision=${encodeURIComponent(revision)}`,
      { method: "DELETE" }
    );
    switchToCreateMode();
    showFeedback("success", `HTTP ${status} · 보고서 #${data.report_id} 삭제 완료 (deleted=${data.deleted})`);
    await Promise.all([loadList(), loadSummary()]);
  } catch (err) {
    showFeedback("error", err.message);
  } finally {
    setBusy(false);
  }
}

// 이벤트 바인딩
els.fieldCategory.addEventListener("change", () => {
  if (!state.selectedReport) {
    renderDetailInputs(els.fieldCategory.value, {}, false);
  }
});

els.searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  state.categoryCode = els.filterCategory.value;
  state.keyword = els.filterKeyword.value.trim();
  state.page = 1;
  loadList();
  loadSummary();
});

els.btnReset.addEventListener("click", () => {
  els.filterCategory.value = "";
  els.filterKeyword.value = "";
  state.categoryCode = "";
  state.keyword = "";
  state.page = 1;
  loadList();
  loadSummary();
});

els.btnPrevPage.addEventListener("click", () => {
  if (state.page > 1) {
    state.page -= 1;
    loadList();
  }
});

els.btnNextPage.addEventListener("click", () => {
  const totalPages = Math.max(1, Math.ceil(state.total / state.pageSize));
  if (state.page < totalPages) {
    state.page += 1;
    loadList();
  }
});

els.btnNewReport.addEventListener("click", switchToCreateMode);
els.reportForm.addEventListener("submit", handleSubmit);
els.btnDelete.addEventListener("click", handleDelete);
els.btnReloadDetail.addEventListener("click", () => {
  if (state.selectedReport) {
    loadDetail(state.selectedReport.report_id);
  }
});

// 초기 로드
initCategorySelects();
switchToCreateMode();
loadSummary();
loadList();

/*
 * 요약:
 * backend/app/api/reports.py의 라우트와 Pydantic 입출력 계약을 기반으로 구현한
 * Vanilla JS 기반 보고서 CRUD Frontend 스크립트입니다.
 * 목록/요약/검색/페이지네이션, 6종 카테고리별 동적 details 입력,
 * revision 기반 낙관적 잠금(수정/삭제), editable=false 조회 전용 보호 및 HTTP 오류 표시를 처리합니다.
 */
