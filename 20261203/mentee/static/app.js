const API_BASE = "/api/v1/reports";

// API_명세서.md 5절의 6종 보고서 유형 및 details 키 정의
const CATEGORY_META = {
  EXPERIMENT: {
    label: "실험",
    fields: [
      { key: "experiment_date", label: "실험일자 (YYYY-MM-DD)", type: "date", required: true },
      { key: "hypothesis", label: "가설", type: "text", required: true },
      { key: "result_summary", label: "결과 요약", type: "textarea", required: true },
    ],
  },
  DAILY_WORK: {
    label: "일일업무",
    fields: [
      { key: "work_date", label: "업무일자 (YYYY-MM-DD)", type: "date", required: true },
      { key: "progress", label: "진행상황", type: "text", required: true },
      { key: "blockers", label: "장애요인 (선택)", type: "text", required: false },
    ],
  },
  RESEARCH_PLAN: {
    label: "연구계획",
    fields: [
      { key: "research_goal", label: "연구 목표", type: "text", required: true },
      { key: "methodology", label: "방법론", type: "textarea", required: true },
      { key: "target_date", label: "목표일자 (YYYY-MM-DD)", type: "date", required: true },
    ],
  },
  DATA_PROCESSING: {
    label: "데이터처리",
    fields: [
      { key: "dataset_name", label: "데이터셋명", type: "text", required: true },
      { key: "processing_steps", label: "처리 과정", type: "textarea", required: true },
      { key: "quality_notes", label: "품질 메모 (선택)", type: "text", required: false },
    ],
  },
  PROMPT: {
    label: "프롬프트",
    fields: [
      { key: "purpose", label: "목적", type: "text", required: true },
      { key: "prompt_text", label: "프롬프트 원문", type: "textarea", required: true },
    ],
  },
  MEETING: {
    label: "회의록",
    fields: [
      {
        key: "meeting_at",
        label: "회의 일시 (ISO 8601 + 타임존)",
        type: "text",
        required: true,
        placeholder: "예: 2026-12-03T10:00:00+09:00",
      },
      { key: "attendees", label: "참석자", type: "text", required: true },
      { key: "decisions", label: "결정사항", type: "textarea", required: true },
    ],
  },
};

const state = {
  page: 1,
  pageSize: 20,
  total: 0,
  categoryCode: "",
  keyword: "",
  mode: "create", // "create" | "view" | "edit"
  selectedReport: null,
  isBusy: false,
};

const els = {
  searchForm: document.getElementById("search-form"),
  filterCategory: document.getElementById("filter-category"),
  filterKeyword: document.getElementById("filter-keyword"),
  btnNewReport: document.getElementById("btn-new-report"),
  listMeta: document.getElementById("list-meta"),
  reportTbody: document.getElementById("report-tbody"),
  btnPrevPage: document.getElementById("btn-prev-page"),
  btnNextPage: document.getElementById("btn-next-page"),
  pageInfo: document.getElementById("page-info"),
  formTitle: document.getElementById("form-title"),
  detailBadge: document.getElementById("detail-badge"),
  reportForm: document.getElementById("report-form"),
  fieldCategory: document.getElementById("field-category"),
  fieldTitle: document.getElementById("field-title"),
  fieldAuthor: document.getElementById("field-author"),
  fieldContent: document.getElementById("field-content"),
  fieldOverview: document.getElementById("field-overview"),
  countTitle: document.getElementById("count-title"),
  countAuthor: document.getElementById("count-author"),
  countContent: document.getElementById("count-content"),
  countOverview: document.getElementById("count-overview"),
  promptVersionInfo: document.getElementById("prompt-version-info"),
  promptVersionVal: document.getElementById("prompt-version-val"),
  detailsContainer: document.getElementById("details-container"),
  readonlyNotice: document.getElementById("readonly-notice"),
  btnEditMode: document.getElementById("btn-edit-mode"),
  btnDelete: document.getElementById("btn-delete"),
  btnSave: document.getElementById("btn-save"),
  btnCancel: document.getElementById("btn-cancel"),
  statusArea: document.getElementById("status-area"),
};

// 명세서 4절: 서버가 붙인 [D33-...] prefix는 편집 입력값에서 제거해 사용 가능
function stripServerPrefix(title) {
  return (title || "").replace(/^\[D33-[^\]]+\]\s*/, "");
}

function getTodayDateString() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function formatIsoWithOffset(dateObj) {
  const y = dateObj.getFullYear();
  const m = String(dateObj.getMonth() + 1).padStart(2, "0");
  const d = String(dateObj.getDate()).padStart(2, "0");
  const hh = String(dateObj.getHours()).padStart(2, "0");
  const mm = String(dateObj.getMinutes()).padStart(2, "0");
  const ss = String(dateObj.getSeconds()).padStart(2, "0");
  const offsetMin = -dateObj.getTimezoneOffset();
  const sign = offsetMin >= 0 ? "+" : "-";
  const absMin = Math.abs(offsetMin);
  const oh = String(Math.floor(absMin / 60)).padStart(2, "0");
  const om = String(absMin % 60).padStart(2, "0");
  return `${y}-${m}-${d}T${hh}:${mm}:${ss}${sign}${oh}:${om}`;
}

function setStatus(type, message) {
  els.statusArea.className = type ? `status-area ${type}` : "status-area";
  els.statusArea.textContent = message;
}

function updateCharCounters() {
  const titleLen = els.fieldTitle.value.trim().length;
  const authorLen = els.fieldAuthor.value.trim().length;
  const contentLen = els.fieldContent.value.trim().length;
  const overviewLen = els.fieldOverview.value.trim().length;

  els.countTitle.textContent = `${titleLen} / 170`;
  els.countAuthor.textContent = `${authorLen} / 100`;
  els.countContent.textContent = `${contentLen} / 20000`;
  els.countOverview.textContent = `${overviewLen} / 1000 (최소 10자)`;
  els.countOverview.classList.toggle("warn", overviewLen > 0 && overviewLen < 10);
}

// 명세서 7절 오류 규격 파싱
function extractErrorMessage(status, data) {
  if (data && data.error) {
    const code = data.error.code ? `[${data.error.code}] ` : "";
    return `HTTP ${status} ${code}${data.error.message || "요청 실패"}`;
  }
  if (data && Array.isArray(data.detail)) {
    const msgs = data.detail.map((d) => {
      const loc = Array.isArray(d.loc) ? d.loc.slice(1).join(".") : "";
      return loc ? `${loc}: ${d.msg}` : d.msg;
    });
    return `HTTP ${status} 입력 오류 - ${msgs.join("; ")}`;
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

function syncActionButtons() {
  const busy = state.isBusy;
  const editable = Boolean(state.selectedReport && state.selectedReport.editable);

  els.btnNewReport.disabled = busy;
  if (state.mode === "create") {
    els.btnEditMode.classList.add("hidden");
    els.btnDelete.classList.add("hidden");
    els.btnSave.classList.remove("hidden");
    els.btnSave.disabled = busy;
    els.btnCancel.disabled = busy;
  } else if (state.mode === "view") {
    els.btnEditMode.classList.remove("hidden");
    els.btnEditMode.disabled = busy || !editable;
    els.btnDelete.classList.remove("hidden");
    els.btnDelete.disabled = busy || !editable;
    els.btnSave.classList.add("hidden");
    els.btnCancel.disabled = busy;
  } else {
    // edit mode
    els.btnEditMode.classList.add("hidden");
    els.btnDelete.classList.remove("hidden");
    els.btnDelete.disabled = busy || !editable;
    els.btnSave.classList.remove("hidden");
    els.btnSave.disabled = busy || !editable;
    els.btnCancel.disabled = busy;
  }
}

function setBusy(busy) {
  state.isBusy = busy;
  syncActionButtons();
}

function initCategorySelects() {
  Object.entries(CATEGORY_META).forEach(([code, meta]) => {
    const filterOpt = document.createElement("option");
    filterOpt.value = code;
    filterOpt.textContent = meta.label;
    els.filterCategory.appendChild(filterOpt);

    const formOpt = document.createElement("option");
    formOpt.value = code;
    formOpt.textContent = meta.label;
    els.fieldCategory.appendChild(formOpt);
  });
  els.fieldCategory.value = "DAILY_WORK";
}

function renderDetailInputs(categoryCode, values = {}, disabled = false, isCreate = false) {
  const meta = CATEGORY_META[categoryCode];
  els.detailsContainer.innerHTML = "";
  if (!meta) return;

  // Wireframe 배치: 필드가 3개인 경우 앞 2개를 2열로, 나머지는 전체 폭으로 배치
  const fields = meta.fields;
  const createFieldNode = (field) => {
    const group = document.createElement("div");
    group.className = "form-group";

    const label = document.createElement("label");
    label.htmlFor = `detail-${field.key}`;
    label.textContent = field.required ? `${field.label} *` : field.label;

    const input =
      field.type === "textarea"
        ? document.createElement("textarea")
        : document.createElement("input");
    if (field.type === "textarea") {
      input.rows = 2;
    } else {
      input.type = field.type;
    }

    input.id = `detail-${field.key}`;
    input.dataset.detailKey = field.key;
    input.required = field.required;
    input.disabled = disabled;
    if (field.placeholder) input.placeholder = field.placeholder;

    if (isCreate && field.type === "date" && !values[field.key]) {
      input.value = getTodayDateString();
    } else {
      input.value = values[field.key] ?? "";
    }

    group.appendChild(label);
    group.appendChild(input);

    if (field.key === "meeting_at" && !disabled) {
      const helper = document.createElement("div");
      helper.className = "meeting-helper";

      const picker = document.createElement("input");
      picker.type = "datetime-local";
      picker.ariaLabel = "회의 일시 선택";
      picker.addEventListener("change", () => {
        if (picker.value) {
          input.value = formatIsoWithOffset(new Date(picker.value));
        }
      });

      const nowBtn = document.createElement("button");
      nowBtn.type = "button";
      nowBtn.className = "btn btn-ghost btn-sm";
      nowBtn.textContent = "현재 시각 적용";
      nowBtn.addEventListener("click", () => {
        input.value = formatIsoWithOffset(new Date());
      });

      helper.appendChild(picker);
      helper.appendChild(nowBtn);
      group.appendChild(helper);
    }

    return group;
  };

  if (fields.length === 3) {
    const row = document.createElement("div");
    row.className = "form-row two-col";
    row.appendChild(createFieldNode(fields[0]));
    row.appendChild(createFieldNode(fields[1]));
    els.detailsContainer.appendChild(row);
    els.detailsContainer.appendChild(createFieldNode(fields[2]));
  } else {
    fields.forEach((f) => els.detailsContainer.appendChild(createFieldNode(f)));
  }
}

function setFormInputsDisabled(disabled) {
  els.fieldTitle.disabled = disabled;
  els.fieldAuthor.disabled = disabled;
  els.fieldContent.disabled = disabled;
  els.fieldOverview.disabled = disabled;
}

function highlightSelectedRow(reportId) {
  els.reportTbody.querySelectorAll("tr").forEach((tr) => {
    const rowId = Number(tr.dataset.reportId);
    tr.classList.toggle("selected", reportId !== null && rowId === reportId);
  });
}

function switchToCreateMode() {
  state.mode = "create";
  state.selectedReport = null;

  els.formTitle.textContent = "신규 보고서 등록";
  els.detailBadge.className = "badge badge-new";
  els.detailBadge.textContent = "신규 등록";

  els.reportForm.reset();
  els.fieldCategory.value = state.categoryCode || "DAILY_WORK";
  els.fieldCategory.disabled = false;
  setFormInputsDisabled(false);

  els.promptVersionInfo.classList.add("hidden");
  els.readonlyNotice.classList.add("hidden");
  renderDetailInputs(els.fieldCategory.value, {}, false, true);
  updateCharCounters();
  highlightSelectedRow(null);
  syncActionButtons();
}

function renderReportDetail(report, mode = "view") {
  state.selectedReport = report;
  state.mode = mode;
  const editable = Boolean(report.editable);
  const inputsDisabled = mode === "view" || !editable;

  els.formTitle.textContent = `보고서 #${report.report_id}`;
  if (!editable) {
    els.detailBadge.className = "badge badge-readonly";
    els.detailBadge.textContent = `rev ${report.revision} · 조회 전용`;
  } else if (mode === "edit") {
    els.detailBadge.className = "badge badge-edit";
    els.detailBadge.textContent = `rev ${report.revision} · 수정 중`;
  } else {
    els.detailBadge.className = "badge badge-view";
    els.detailBadge.textContent = `rev ${report.revision} · 상세 조회`;
  }

  // 명세서 5절: 수정 화면에서는 기존 category_code 유지 및 비활성화
  els.fieldCategory.value = report.category_code;
  els.fieldCategory.disabled = true;

  els.fieldTitle.value = mode === "edit" ? stripServerPrefix(report.title) : report.title || "";
  els.fieldAuthor.value = report.author || "";
  els.fieldContent.value = report.content || "";
  els.fieldOverview.value = report.overview || "";
  setFormInputsDisabled(inputsDisabled);

  if (report.category_code === "PROMPT" && report.active_version_no !== null && report.active_version_no !== undefined) {
    els.promptVersionVal.textContent = String(report.active_version_no);
    els.promptVersionInfo.classList.remove("hidden");
  } else {
    els.promptVersionInfo.classList.add("hidden");
  }

  els.readonlyNotice.classList.toggle("hidden", editable);
  renderDetailInputs(report.category_code, report.details || {}, inputsDisabled, false);
  updateCharCounters();
  highlightSelectedRow(report.report_id);
  syncActionButtons();
}

async function loadList() {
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
    els.pageInfo.textContent = `${data.page} / ${totalPages}`;
    els.btnPrevPage.disabled = data.page <= 1;
    els.btnNextPage.disabled = data.page >= totalPages;

    els.reportTbody.innerHTML = "";
    if (data.rows.length === 0) {
      els.reportTbody.innerHTML =
        '<tr><td colspan="5" class="empty-cell">조회된 보고서가 없습니다.</td></tr>';
      return { ok: true };
    }

    data.rows.forEach((row) => {
      const tr = document.createElement("tr");
      tr.dataset.reportId = String(row.report_id);
      if (state.selectedReport && state.selectedReport.report_id === row.report_id) {
        tr.classList.add("selected");
      }

      const catLabel = CATEGORY_META[row.category_code]
        ? CATEGORY_META[row.category_code].label
        : row.category_code;

      const tdId = document.createElement("td");
      tdId.className = "tabular";
      tdId.textContent = String(row.report_id);

      const tdTitle = document.createElement("td");
      tdTitle.className = "cell-title";
      tdTitle.textContent = row.title;
      tdTitle.title = row.title;

      const tdCat = document.createElement("td");
      tdCat.textContent = catLabel;

      const tdRev = document.createElement("td");
      tdRev.className = "cell-rev tabular";
      tdRev.textContent = String(row.revision);

      const tdAction = document.createElement("td");
      tdAction.className = "cell-action";
      const viewBtn = document.createElement("button");
      viewBtn.type = "button";
      viewBtn.className = "btn btn-ghost btn-sm";
      viewBtn.textContent = row.editable ? "편집" : "조회";
      viewBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        loadDetail(row.report_id);
      });
      tdAction.appendChild(viewBtn);

      tr.appendChild(tdId);
      tr.appendChild(tdTitle);
      tr.appendChild(tdCat);
      tr.appendChild(tdRev);
      tr.appendChild(tdAction);
      tr.addEventListener("click", () => loadDetail(row.report_id));
      els.reportTbody.appendChild(tr);
    });
    return { ok: true };
  } catch (err) {
    setStatus("error", `목록 조회 실패: ${err.message}`);
    return { ok: false, error: err };
  }
}

async function loadDetail(reportId) {
  try {
    const { status, data } = await requestJson(`${API_BASE}/${reportId}`);
    renderReportDetail(data, "view");
    setStatus("success", `HTTP ${status} · 보고서 #${data.report_id} 조회 완료 (revision ${data.revision})`);
  } catch (err) {
    if (err.status === 404) {
      // 명세서 7절: 404 시 상세 닫기
      switchToCreateMode();
    }
    setStatus("error", err.message);
  }
}

function collectAndValidatePayload() {
  const category_code = els.fieldCategory.value;
  const title = els.fieldTitle.value.trim();
  const author = els.fieldAuthor.value.trim();
  const content = els.fieldContent.value.trim();
  const overview = els.fieldOverview.value.trim();

  if (!category_code || !CATEGORY_META[category_code]) {
    throw new Error("유효한 보고서 유형을 선택해 주세요.");
  }
  if (!title || !author || !content) {
    throw new Error("제목, 작성자, 본문은 필수입니다.");
  }
  if (overview.length < 10) {
    throw new Error("검색용 개요는 공백 제외 최소 10자 이상이어야 합니다.");
  }

  const details = {};
  for (const field of CATEGORY_META[category_code].fields) {
    const input = els.detailsContainer.querySelector(`[data-detail-key="${field.key}"]`);
    const val = input ? input.value.trim() : "";
    if (field.required && !val) {
      throw new Error(`'${field.label}' 항목은 필수입니다.`);
    }
    if (field.type === "date" && !/^\d{4}-\d{2}-\d{2}$/.test(val)) {
      throw new Error(`'${field.label}'은 YYYY-MM-DD 형식이어야 합니다.`);
    }
    if (field.key === "meeting_at" && !/(Z|[+-]\d{2}:\d{2})$/.test(val)) {
      throw new Error("회의 일시(meeting_at)에는 타임존(예: +09:00 또는 Z)이 포함되어야 합니다.");
    }
    details[field.key] = val;
  }

  return { category_code, title, author, content, overview, details };
}

async function handleSave(event) {
  event.preventDefault();
  if (state.isBusy || state.mode === "view") return;

  let payload;
  try {
    payload = collectAndValidatePayload();
  } catch (validationErr) {
    setStatus("error", `입력 검증 오류: ${validationErr.message}`);
    return;
  }

  const isEdit = state.mode === "edit" && state.selectedReport;
  if (isEdit && !state.selectedReport.editable) {
    setStatus("error", "조회 전용(editable=false) 보고서는 수정할 수 없습니다.");
    return;
  }

  setBusy(true);
  let saveResultMessage = "";
  try {
    if (isEdit) {
      const body = { ...payload, revision: state.selectedReport.revision };
      const { status, data } = await requestJson(`${API_BASE}/${state.selectedReport.report_id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      renderReportDetail(data, "view");
      saveResultMessage = `HTTP ${status} · 보고서 #${data.report_id} 수정 완료 (revision ${data.revision})`;
    } else {
      const { status, data } = await requestJson(API_BASE, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      renderReportDetail(data, "view");
      saveResultMessage = `HTTP ${status} · 보고서 #${data.report_id} 등록 완료 (revision ${data.revision})`;
    }
  } catch (err) {
    if (err.status === 409) {
      setStatus("error", `${err.message} 목록에서 해당 보고서를 다시 조회한 뒤 수정해 주세요.`);
    } else {
      setStatus("error", err.message);
    }
    setBusy(false);
    return;
  }

  // 명세서 7절: 저장은 성공했지만 목록 새로고침만 실패한 경우 두 결과를 구분
  const listRes = await loadList();
  if (listRes.ok) {
    setStatus("success", saveResultMessage);
  } else {
    setStatus(
      "error",
      `${saveResultMessage} (단, 목록 새로고침 실패: ${listRes.error.message})`
    );
  }
  setBusy(false);
}

async function handleDelete() {
  if (state.isBusy || !state.selectedReport) return;
  if (!state.selectedReport.editable) {
    setStatus("error", "조회 전용(editable=false) 보고서는 삭제할 수 없습니다.");
    return;
  }

  const { report_id, revision } = state.selectedReport;
  if (!window.confirm(`보고서 #${report_id} (revision ${revision})를 삭제하시겠습니까?`)) {
    return;
  }

  setBusy(true);
  let deleteMessage = "";
  try {
    const { status, data } = await requestJson(
      `${API_BASE}/${report_id}?revision=${encodeURIComponent(revision)}`,
      { method: "DELETE" }
    );
    switchToCreateMode();
    deleteMessage = `HTTP ${status} · 보고서 #${data.report_id} 삭제 완료 (deleted=${data.deleted})`;
  } catch (err) {
    if (err.status === 404) {
      switchToCreateMode();
    }
    setStatus("error", err.message);
    setBusy(false);
    return;
  }

  const listRes = await loadList();
  if (listRes.ok) {
    setStatus("success", deleteMessage);
  } else {
    setStatus("error", `${deleteMessage} (단, 목록 새로고침 실패: ${listRes.error.message})`);
  }
  setBusy(false);
}

// 이벤트 바인딩
els.reportForm.addEventListener("input", updateCharCounters);

els.fieldCategory.addEventListener("change", () => {
  if (state.mode === "create") {
    renderDetailInputs(els.fieldCategory.value, {}, false, true);
  }
});

els.searchForm.addEventListener("submit", (e) => {
  e.preventDefault();
  state.categoryCode = els.filterCategory.value;
  state.keyword = els.filterKeyword.value.trim();
  state.page = 1;
  loadList();
});

els.filterCategory.addEventListener("change", () => {
  state.categoryCode = els.filterCategory.value;
  state.page = 1;
  loadList();
});

els.btnNewReport.addEventListener("click", () => {
  switchToCreateMode();
  setStatus("", "신규 보고서를 작성할 수 있습니다.");
});

els.btnEditMode.addEventListener("click", () => {
  if (state.selectedReport && state.selectedReport.editable) {
    renderReportDetail(state.selectedReport, "edit");
    setStatus("", `보고서 #${state.selectedReport.report_id} 수정 모드입니다.`);
  }
});

els.btnCancel.addEventListener("click", () => {
  if (state.mode === "edit" && state.selectedReport) {
    renderReportDetail(state.selectedReport, "view");
    setStatus("", "수정을 취소하고 상세 보기 상태로 돌아왔습니다.");
  } else {
    switchToCreateMode();
    setStatus("", "입력을 초기화했습니다.");
  }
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

els.reportForm.addEventListener("submit", handleSave);
els.btnDelete.addEventListener("click", handleDelete);

// 초기 로드
initCategorySelects();
switchToCreateMode();
loadList();

/*
 * 요약:
 * API_명세서.md와 Wireframe.png를 기준으로 구현한 실습 02 보고서 CRUD Frontend 스크립트입니다.
 * 상단 유형/제목 검색, 좌측 보고서 목록 및 페이지네이션, 우측 상세/등록/수정 폼 전환과
 * 6종 카테고리별 동적 details 입력, [D33-...] prefix 정리, PROMPT active_version_no 표시,
 * 저장·목록 갱신 오류 분리 및 revision 기반 낙관적 잠금을 처리합니다.
 */
