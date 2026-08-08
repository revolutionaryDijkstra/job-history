<template>
  <main class="shell">
    <section class="topbar">
      <div>
        <p class="eyebrow">Job Application Tracker</p>
        <h1>秋招投递记录</h1>
      </div>
      <button class="primary-action" :disabled="isSaving" @click="openCreate">
        <Plus :size="18" />
        新增记录
      </button>
    </section>

    <div v-if="apiError" class="notice error">{{ apiError }}</div>
    <div v-else-if="isLoading" class="notice">正在连接本地数据库...</div>

    <section class="stats-grid">
      <article class="stat">
        <span>总投递</span>
        <strong>{{ stats.total }}</strong>
      </article>
      <article class="stat">
        <span>进行中</span>
        <strong>{{ stats.active }}</strong>
      </article>
      <article class="stat">
        <span>面试中</span>
        <strong>{{ stats.interviewing }}</strong>
      </article>
      <article class="stat">
        <span>终止/拒绝</span>
        <strong>{{ stats.stopped }}</strong>
      </article>
    </section>

    <section class="workspace">
      <aside class="panel filters">
        <div class="panel-title">
          <Filter :size="18" />
          <span>筛选</span>
        </div>
        <label class="field">
          <span>关键词</span>
          <div class="search-box">
            <Search :size="17" />
            <input v-model.trim="filters.keyword" placeholder="公司、岗位、面经" />
          </div>
        </label>
        <label class="field">
          <span>状态</span>
          <select v-model="filters.status">
            <option value="">全部状态</option>
            <option v-for="status in statuses" :key="status" :value="status">{{ status }}</option>
          </select>
        </label>
        <label class="field">
          <span>批次</span>
          <select v-model="filters.recruitmentBatch">
            <option value="">全部批次</option>
            <option v-for="batch in recruitmentBatches" :key="batch" :value="batch">{{ batch }}</option>
          </select>
        </label>
        <label class="field">
          <span>进度</span>
          <select v-model="filters.stage">
            <option value="">全部进度</option>
            <option v-for="stage in stageOptions" :key="stage" :value="stage">{{ stage }}</option>
          </select>
        </label>
        <button class="ghost-action" @click="resetFilters">
          <X :size="16" />
          清空筛选
        </button>
        <button class="ghost-action" @click="exportCsv">
          <Download :size="16" />
          导出 CSV
        </button>
      </aside>

      <section class="panel records">
        <div class="records-head">
          <div class="panel-title">
            <ListChecks :size="18" />
            <span>记录列表</span>
          </div>
          <span class="count">{{ filteredApplications.length }} 条</span>
        </div>

        <div v-if="filteredApplications.length" class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>公司</th>
                <th>岗位</th>
                <th>批次</th>
                <th>进度</th>
                <th>状态</th>
                <th>投递日期</th>
                <th>投递入口</th>
                <th>面试</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in paginatedApplications"
                :key="item.id"
                :class="{ selected: selectedId === item.id }"
                @click="openDetail(item)"
              >
                <td>
                  <strong>{{ item.company }}</strong>
                  <small>{{ shortText(item.notes || item.experience) }}</small>
                </td>
                <td>{{ item.position }}</td>
                <td><span class="batch-pill">{{ item.recruitmentBatch || "正式批" }}</span></td>
                <td><span class="stage-pill">{{ item.stage }}</span></td>
                <td><span class="status-pill" :data-status="item.status">{{ item.status }}</span></td>
                <td>{{ item.appliedDate || "未记录" }}</td>
                <td>
                  <a
                    v-if="isUrl(item.applicationLink)"
                    class="table-link"
                    :href="normalizedUrl(item.applicationLink)"
                    target="_blank"
                    rel="noreferrer"
                    @click.stop
                  >
                    打开链接
                  </a>
                  <span v-else>{{ item.applicationLink || "未记录" }}</span>
                </td>
                <td>{{ item.interviewRound || "暂无" }}</td>
                <td class="row-actions">
                  <button class="icon-button" title="查看详情" @click.stop="openDetail(item)">
                    <NotebookText :size="16" />
                  </button>
                  <button class="icon-button" title="编辑" @click.stop="openEdit(item)">
                    <Pencil :size="16" />
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="filteredApplications.length" class="pagination">
          <span>第 {{ currentPage }} / {{ totalPages }} 页 · 显示 {{ pageStart }}-{{ pageEnd }} 条</span>
          <div class="page-actions">
            <button class="ghost-action page-button" :disabled="currentPage === 1" @click="currentPage -= 1">上一页</button>
            <button
              v-for="page in visiblePages"
              :key="page"
              class="page-number"
              :class="{ active: currentPage === page }"
              @click="currentPage = page"
            >
              {{ page }}
            </button>
            <button class="ghost-action page-button" :disabled="currentPage === totalPages" @click="currentPage += 1">
              下一页
            </button>
          </div>
        </div>

        <div v-else class="empty-state">
          <BriefcaseBusiness :size="42" />
          <h2>还没有符合条件的记录</h2>
          <p>新增第一条投递后，这里会显示完整进度。</p>
        </div>
      </section>
    </section>

    <div v-if="isDetailOpen && selectedApplication" class="modal-backdrop" @click.self="closeDetail">
      <section class="detail-modal">
        <div class="detail-head">
          <div>
            <p>{{ selectedApplication.company }}</p>
            <h2>{{ selectedApplication.position }}</h2>
          </div>
          <div class="detail-actions">
            <button class="icon-button" title="编辑" @click="openEdit(selectedApplication)">
              <Pencil :size="17" />
            </button>
            <button class="icon-button danger" title="删除" @click="removeApplication(selectedApplication.id)">
              <Trash2 :size="17" />
            </button>
            <button type="button" class="icon-button" title="关闭" @click="closeDetail">
              <X :size="18" />
            </button>
          </div>
        </div>

        <div class="detail-summary">
          <span class="batch-pill">{{ selectedApplication.recruitmentBatch || "正式批" }}</span>
          <span class="stage-pill">{{ selectedApplication.stage }}</span>
          <span class="status-pill" :data-status="selectedApplication.status">{{ selectedApplication.status }}</span>
        </div>

        <div class="timeline">
          <div>
            <CalendarDays :size="16" />
            <span>投递：{{ selectedApplication.appliedDate || "未记录" }}</span>
          </div>
          <div>
            <Check :size="16" />
            <span>面试：{{ selectedApplication.interviewRound || "暂无" }}</span>
          </div>
          <div>
            <ExternalLink :size="16" />
            <a
              v-if="isUrl(selectedApplication.applicationLink)"
              :href="normalizedUrl(selectedApplication.applicationLink)"
              target="_blank"
              rel="noreferrer"
            >
              打开投递链接
            </a>
            <span v-else>投递入口：{{ selectedApplication.applicationLink || "未记录" }}</span>
          </div>
        </div>

        <article class="note-block">
          <h3>笔试记录</h3>
          <p>{{ selectedApplication.writtenTest || "暂无记录" }}</p>
        </article>
        <article class="note-block">
          <h3>面经</h3>
          <p>{{ selectedApplication.experience || "暂无记录" }}</p>
        </article>
        <article class="note-block">
          <h3>终止/拒绝原因</h3>
          <p>{{ selectedApplication.terminationReason || "暂无记录" }}</p>
        </article>
        <article class="note-block">
          <h3>备注</h3>
          <p>{{ selectedApplication.notes || "暂无记录" }}</p>
        </article>
      </section>
    </div>

    <div v-if="isEditorOpen" class="modal-backdrop" @click.self="closeEditor">
      <form class="editor" @submit.prevent="saveApplication">
        <div class="editor-head">
          <div>
            <p>{{ editingId ? "编辑记录" : "新增记录" }}</p>
            <h2>{{ form.company || "新的投递" }}</h2>
          </div>
          <button type="button" class="icon-button" title="关闭" @click="closeEditor">
            <X :size="18" />
          </button>
        </div>

        <div class="form-grid">
          <label class="field">
            <span>公司名称</span>
            <input v-model.trim="form.company" required />
          </label>
          <label class="field">
            <span>岗位名称</span>
            <input v-model.trim="form.position" required />
          </label>
          <label class="field">
            <span>秋招批次</span>
            <select v-model="form.recruitmentBatch">
              <option v-for="batch in recruitmentBatches" :key="batch" :value="batch">{{ batch }}</option>
            </select>
          </label>
          <label class="field">
            <span>投递日期</span>
            <input v-model="form.appliedDate" type="date" />
          </label>
          <label class="field">
            <span>投递地址/公众号</span>
            <input v-model.trim="form.applicationLink" placeholder="https://... 或微信公众号名称" />
          </label>
          <label class="field">
            <span>状态</span>
            <select v-model="form.status">
              <option v-for="status in statuses" :key="status" :value="status">{{ status }}</option>
            </select>
          </label>
          <label class="field">
            <span>当前进度</span>
            <input v-model.trim="form.stage" list="stage-list" placeholder="一面、二面、HR 面、加面..." required />
          </label>
          <label class="field">
            <span>面试轮次</span>
            <input v-model.trim="form.interviewRound" placeholder="第 1 轮 / HR 面 / 主管面" />
          </label>
          <label class="field">
            <span>最近面试日期</span>
            <input v-model="form.interviewDate" type="date" />
          </label>
        </div>

        <datalist id="stage-list">
          <option v-for="stage in stageOptions" :key="stage" :value="stage" />
        </datalist>

        <label class="field">
          <span>笔试记录</span>
          <textarea v-model.trim="form.writtenTest" rows="3" />
        </label>
        <label class="field">
          <span>面经</span>
          <textarea v-model.trim="form.experience" rows="5" />
        </label>
        <label class="field">
          <span>终止/拒绝原因</span>
          <textarea v-model.trim="form.terminationReason" rows="3" />
        </label>
        <label class="field">
          <span>备注</span>
          <textarea v-model.trim="form.notes" rows="3" />
        </label>

        <div class="editor-actions">
          <button type="button" class="ghost-action" @click="closeEditor">取消</button>
          <button type="submit" class="primary-action" :disabled="isSaving">
            <FilePenLine :size="17" />
            {{ isSaving ? "保存中" : "保存" }}
          </button>
        </div>
      </form>
    </div>
  </main>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";

const storageKey = "job-history-vue-applications";
const apiBase = import.meta.env.VITE_API_BASE || "http://127.0.0.1:8000";
const statuses = ["进行中", "已通过", "已终止", "已拒绝", "已放弃"];
const recruitmentBatches = ["正式批", "提前批", "其他"];
const defaultStages = ["已投递", "笔试", "一面", "二面", "三面", "HR 面", "Offer", "已终止"];

const applications = ref([]);
const selectedId = ref("");
const isEditorOpen = ref(false);
const isDetailOpen = ref(false);
const editingId = ref("");
const isLoading = ref(false);
const isSaving = ref(false);
const apiError = ref("");
const currentPage = ref(1);
const pageSize = 10;
const statusPriority = {
  已通过: 0,
  进行中: 1,
  已终止: 2,
  已拒绝: 3,
  已放弃: 4,
};

const filters = reactive({
  keyword: "",
  status: "",
  recruitmentBatch: "",
  stage: "",
});

const emptyForm = () => ({
  company: "",
  position: "",
  recruitmentBatch: "正式批",
  appliedDate: "",
  applicationLink: "",
  status: "进行中",
  stage: "已投递",
  writtenTest: "",
  interviewRound: "",
  interviewDate: "",
  experience: "",
  terminationReason: "",
  notes: "",
});

const form = reactive(emptyForm());

const stageOptions = computed(() => {
  return [...new Set([...defaultStages, ...applications.value.map((item) => item.stage).filter(Boolean)])];
});

const filteredApplications = computed(() => {
  const keyword = filters.keyword.toLowerCase();
  return applications.value
    .filter((item) => {
      const text = [
        item.company,
        item.position,
        item.recruitmentBatch,
        item.stage,
        item.applicationLink,
        item.writtenTest,
        item.experience,
        item.notes,
      ]
        .join(" ")
        .toLowerCase();
      return !keyword || text.includes(keyword);
    })
    .filter((item) => !filters.status || item.status === filters.status)
    .filter((item) => !filters.recruitmentBatch || (item.recruitmentBatch || "正式批") === filters.recruitmentBatch)
    .filter((item) => !filters.stage || item.stage === filters.stage)
    .sort(compareApplications);
});

const selectedApplication = computed(() => {
  return applications.value.find((item) => item.id === selectedId.value) || filteredApplications.value[0] || null;
});

const totalPages = computed(() => Math.max(1, Math.ceil(filteredApplications.value.length / pageSize)));

const paginatedApplications = computed(() => {
  const start = (currentPage.value - 1) * pageSize;
  return filteredApplications.value.slice(start, start + pageSize);
});

const pageStart = computed(() => {
  if (!filteredApplications.value.length) return 0;
  return (currentPage.value - 1) * pageSize + 1;
});

const pageEnd = computed(() => Math.min(currentPage.value * pageSize, filteredApplications.value.length));

const visiblePages = computed(() => {
  const start = Math.max(1, currentPage.value - 2);
  const end = Math.min(totalPages.value, start + 4);
  return Array.from({ length: end - start + 1 }, (_, index) => start + index);
});

const stats = computed(() => {
  const total = applications.value.length;
  const active = applications.value.filter((item) => item.status === "进行中").length;
  const interviewing = applications.value.filter((item) => /面|interview/i.test(item.stage + item.interviewRound)).length;
  const stopped = applications.value.filter((item) => ["已终止", "已拒绝", "已放弃"].includes(item.status)).length;
  return { total, active, interviewing, stopped };
});

function assignForm(source) {
  Object.assign(form, emptyForm(), source);
}

function openCreate() {
  editingId.value = "";
  assignForm(emptyForm());
  isEditorOpen.value = true;
}

function openEdit(item) {
  editingId.value = item.id;
  assignForm(item);
  isEditorOpen.value = true;
  isDetailOpen.value = false;
}

function closeEditor() {
  isEditorOpen.value = false;
}

function openDetail(item) {
  selectedId.value = item.id;
  isDetailOpen.value = true;
}

function closeDetail() {
  isDetailOpen.value = false;
}

async function apiRequest(path, options = {}) {
  apiError.value = "";
  const response = await fetch(`${apiBase}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    let message = "请求失败";
    try {
      const body = await response.json();
      message = body.detail || message;
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  if (response.status === 204) return null;
  return response.json();
}

async function loadApplications() {
  isLoading.value = true;
  try {
    const data = await apiRequest("/api/applications");
    applications.value = data;

    if (!data.length) {
      await migrateLocalStorage();
    }

    selectedId.value = applications.value[0]?.id || "";
  } catch (error) {
    apiError.value = `无法连接后端：${error.message}`;
  } finally {
    isLoading.value = false;
  }
}

async function migrateLocalStorage() {
  const stored = JSON.parse(localStorage.getItem(storageKey) || "null");
  if (!Array.isArray(stored) || !stored.length) return;

  const migrated = [];
  for (const item of stored) {
    migrated.push(
      await apiRequest("/api/applications", {
        method: "POST",
        body: JSON.stringify(toPayload(item)),
      }),
    );
  }
  applications.value = migrated;
  localStorage.removeItem(storageKey);
}

function toPayload(source) {
  return {
    company: source.company?.trim() || "",
    position: source.position?.trim() || "",
    recruitmentBatch: source.recruitmentBatch || "正式批",
    appliedDate: source.appliedDate || "",
    applicationLink: source.applicationLink?.trim() || "",
    status: source.status || "进行中",
    stage: source.stage?.trim() || "已投递",
    writtenTest: source.writtenTest || "",
    interviewRound: source.interviewRound || "",
    interviewDate: source.interviewDate || "",
    experience: source.experience || "",
    terminationReason: source.terminationReason || "",
    notes: source.notes || "",
  };
}

async function saveApplication() {
  const payload = toPayload(form);
  if (!payload.company || !payload.position) return;

  isSaving.value = true;
  try {
    if (editingId.value) {
      const updated = await apiRequest(`/api/applications/${editingId.value}`, {
        method: "PUT",
        body: JSON.stringify(payload),
      });
      applications.value = applications.value.map((item) => (item.id === editingId.value ? updated : item));
      selectedId.value = updated.id;
    } else {
      const created = await apiRequest("/api/applications", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      applications.value = [created, ...applications.value];
      selectedId.value = created.id;
    }
    currentPage.value = Math.max(1, Math.ceil((filteredApplications.value.findIndex((item) => item.id === selectedId.value) + 1) / pageSize));
    closeEditor();
  } catch (error) {
    apiError.value = `保存失败：${error.message}`;
  } finally {
    isSaving.value = false;
  }
}

async function removeApplication(id) {
  const item = applications.value.find((row) => row.id === id);
  if (!item || !confirm(`删除 ${item.company} - ${item.position}？`)) return;

  try {
    await apiRequest(`/api/applications/${id}`, { method: "DELETE" });
    applications.value = applications.value.filter((row) => row.id !== id);
    selectedId.value = applications.value[0]?.id || "";
    isDetailOpen.value = false;
  } catch (error) {
    apiError.value = `删除失败：${error.message}`;
  }
}

function selectApplication(id) {
  selectedId.value = id;
}

function resetFilters() {
  filters.keyword = "";
  filters.status = "";
  filters.recruitmentBatch = "";
  filters.stage = "";
  currentPage.value = 1;
}

function shortText(value) {
  if (!value) return "暂无备注";
  return value.length > 26 ? `${value.slice(0, 26)}...` : value;
}

function exportCsv() {
  const headers = [
    "公司",
    "岗位",
    "秋招批次",
    "投递日期",
    "投递地址/公众号",
    "状态",
    "进度",
    "笔试",
    "面试轮次",
    "面试日期",
    "面经",
    "终止原因",
    "备注",
  ];
  const rows = filteredApplications.value.map((item) => [
    item.company,
    item.position,
    item.recruitmentBatch || "正式批",
    item.appliedDate,
    item.applicationLink,
    item.status,
    item.stage,
    item.writtenTest,
    item.interviewRound,
    item.interviewDate,
    item.experience,
    item.terminationReason,
    item.notes,
  ]);
  const csv = [headers, ...rows]
    .map((row) => row.map((cell) => `"${String(cell || "").replaceAll('"', '""')}"`).join(","))
    .join("\n");
  const blob = new Blob([`\ufeff${csv}`], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "job-applications.csv";
  link.click();
  URL.revokeObjectURL(url);
}

function isUrl(value) {
  return /^https?:\/\//i.test(value || "");
}

function normalizedUrl(value) {
  return value || "";
}

function compareApplications(a, b) {
  const statusA = statusPriority[a.status] ?? 99;
  const statusB = statusPriority[b.status] ?? 99;
  if (statusA !== statusB) return statusA - statusB;

  const dateA = a.appliedDate || "";
  const dateB = b.appliedDate || "";
  if (dateA !== dateB) return dateB.localeCompare(dateA);

  return (b.updatedAt || "").localeCompare(a.updatedAt || "");
}

watch(
  () => [filters.keyword, filters.status, filters.recruitmentBatch, filters.stage],
  () => {
    currentPage.value = 1;
  },
);

watch(totalPages, (value) => {
  if (currentPage.value > value) {
    currentPage.value = value;
  }
});

onMounted(loadApplications);
</script>
