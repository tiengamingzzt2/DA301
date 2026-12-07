import { gunzipSync, zipSync } from "fflate";

export type CsvRow = Record<string, string>;
export type Mode = "standard" | "replace-a" | "replace-b" | "replay";
export type Status = "RUNNING" | "PASS" | "STOP";
export type CheckName = "replay" | "missing-column";

type Clock = { elapsed_seconds?: number };
export type SkillEvent = Clock & { kind: "skill"; skill: number; name: string; status: Status; seconds?: number };
export type GateEvent = Clock & { kind: "gate"; gate: number; status: Status; message?: string };
export type LogEvent = Clock & { kind: "log" | "error"; message: string };
export type Insight = { evidence: string; meaning: string; action: string; limitation: string };
export type Benchmark = { mode: "period" | "manual"; current: string; reference: string; values: Record<string, string>; directions: Record<string, "higher" | "lower"> };
export type Comparison = Insight & { metric: string; name: string; unit: string; actual: string | null; baseline: string | null; delta: string | null; relative_change: string | null; outcome: string; interpretation: string };
export type Support = { config: Benchmark; comparisons: Comparison[]; insights: Record<string, Insight>; method: string };
export type ReviewRecord = { stage: number; reviewer: string; decision: "approve" | "reject" | "revise"; note: string; at_utc: string; technical_status: string; evidence_sha256: Record<string, string> };
export type ReviewEvent = { kind: "review"; stage: number; technical_status: "PASS"; timeout_seconds: number; preview: { title: string; summary: Record<string, unknown> | null; tables: { name: string; total_rows: number; rows: CsvRow[] }[]; charts: { name: string; src: string }[]; replay?: Replay | null; support: Support | null; report: string | null; evidence_sha256: Record<string, string> } };
export type Artifact = Clock & { kind: "artifact"; name: string; directory: "data" | "reports" | "charts" | "logs"; bytes: number; gzip_base64: string };
export type ReplayRun = { before: number; after: number; unique: number; duplicates: number; revenue: string };
export type Replay = { first: ReplayRun; second: ReplayRun; same_keys: boolean; key_sha256: string };
export type Check = Clock & { kind: "check"; status: "PASS" } & (
  { check: "replay" } & Replay
  | { check: "missing-column"; gate: number; rejected: boolean; unchanged_files: number; same_hashes: boolean; message: string }
);

export type RunResult = Clock & {
  kind: "result"; run_id: string; mode: Mode; input_label: string; replay: Replay | null;
  support?: Support; reviews?: ReviewRecord[];
  quality: {
    raw: number; source_A: number; source_B: number; clean: number; quarantine: number; duplicates: number;
    enriched: number; event_rows: number; event_keys: number; event_unmatched: number; monthly_unit_keys: number;
    revenue_before: string; revenue_after: string; join_delta: string; outliers: number; monthly_missing_target: number;
    quality_after: { field: string; missing_count: number; invalid_reference: number; invalid_other: number }[];
  };
  eda: {
    stats: { n: number; mean: string; median: number; std: number; ddof: number; min: number; max: number; p25: number; p75: number };
    correlation: { rho: number | null; p_display: string; p_value: number | null; N_valid: number; N_excluded: number };
    web_histogram: { bin: string; count: number }[];
  };
  diagnostic: { total_delta_gp: string; dimension_residuals: Record<string, string> };
  tables: Record<"profile" | "eda_monthly" | "eda_shelf" | "eda_categories" | "outliers" | "kpi" |
    "quarters" | "categories" | "stores" | "expiry" | "mix" | "hypotheses" | "channels", CsvRow[]>;
};

export type LogItem = SkillEvent | GateEvent | LogEvent;
export type AgentEvent = LogItem | Artifact | RunResult | Check | ReviewEvent | ({ kind: "reviewed" } & ReviewRecord) | { kind: "session"; token: string; run_id: string };
const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/$/, "");

export async function submitReview(token: string, answer: { stage: number; reviewer: string; decision: string; note: string }) {
  const response = await fetch(`${API_BASE}/api/reviews/${token}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(answer) });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    throw new Error(typeof error?.detail === "string" ? error.detail : "Không gửi được quyết định duyệt.");
  }
}

export type Catalog = {
  datasets: { id: string; label: string; history_rows: number; year: number }[];
  upload_max_bytes: number;
};

export async function catalog(signal: AbortSignal, onAttempt?: (attempt: number) => void): Promise<Catalog> {
  let failure = new Error("Chưa kết nối được máy chủ xử lý. Hãy thử kết nối lại.");
  for (let attempt = 1; attempt <= 4; attempt++) {
    if (signal.aborted) throw new DOMException("Đã hủy kết nối", "AbortError");
    onAttempt?.(attempt);
    const request = new AbortController();
    const cancel = () => request.abort();
    signal.addEventListener("abort", cancel, { once: true });
    const timeout = window.setTimeout(() => request.abort(), 20_000);
    try {
      const response = await fetch(`${API_BASE}/api/datasets`, { cache: "no-store", signal: request.signal });
      if (!response.ok) throw new Error("Máy chủ chưa sẵn sàng. Hãy thử kết nối lại.");
      const data = await response.json();
      if (!Array.isArray(data?.datasets) || !data.datasets.length ||
          typeof data.upload_max_bytes !== "number" || data.upload_max_bytes <= 0) {
        throw new Error("Máy chủ chưa trả được danh mục dữ liệu. Hãy thử kết nối lại.");
      }
      return data;
    } catch (error) {
      if (signal.aborted) throw new DOMException("Đã hủy kết nối", "AbortError");
      failure = error instanceof DOMException && error.name === "AbortError"
        ? new Error("Máy chủ phản hồi quá lâu. Bấm Thử kết nối lại để kiểm tra lại.")
        : error instanceof TypeError ? new Error("Không liên lạc được máy chủ. Kiểm tra đường truyền rồi bấm Thử kết nối lại.")
        : error instanceof SyntaxError ? new Error("Máy chủ chưa trả được danh mục dữ liệu. Hãy thử kết nối lại.")
        : error instanceof Error ? error : failure;
    } finally {
      window.clearTimeout(timeout);
      signal.removeEventListener("abort", cancel);
    }
    if (attempt < 4) {
      await new Promise<void>((resolve, reject) => {
        const stop = () => {
          window.clearTimeout(pause);
          signal.removeEventListener("abort", stop);
          reject(new DOMException("Đã hủy kết nối", "AbortError"));
        };
        const pause = window.setTimeout(() => {
          signal.removeEventListener("abort", stop);
          resolve();
        }, 1500);
        signal.addEventListener("abort", stop, { once: true });
        if (signal.aborted) stop();
      });
    }
  }
  throw failure;
}

export async function streamAgent(
  path: "/api/run" | `/api/checks/${CheckName}`,
  receive: (item: AgentEvent) => void,
  signal: AbortSignal,
  form?: FormData,
) {
  const response = await fetch(`${API_BASE}${path}`, { method: "POST", body: form, signal });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    const detail = typeof error?.detail === "string" ? error.detail : `Yêu cầu lỗi (HTTP ${response.status}).`;
    throw new Error(detail);
  }
  if (!response.body || !response.headers.get("content-type")?.includes("text/event-stream")) {
    throw new Error("API chưa trả luồng sự kiện của Agent.");
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let text = "";
  let terminal = false;

  function deliver(block: string) {
    const data = block.split("\n").filter((line) => line.startsWith("data: ")).map((line) => line.slice(6)).join("\n");
    if (!data) return;
    const event = JSON.parse(data) as AgentEvent;
    if (event.kind === "result" || event.kind === "error" || event.kind === "check") terminal = true;
    receive(event);
  }

  try {
    for (;;) {
      const { done, value } = await reader.read();
      text += decoder.decode(value, { stream: !done });
      let end: number;
      while ((end = text.indexOf("\n\n")) !== -1) {
        const block = text.slice(0, end);
        text = text.slice(end + 2);
        deliver(block);
      }
      if (done) break;
    }
    if (text.trim()) deliver(text);
    if (!terminal) throw new Error("Kết nối kết thúc trước khi Agent trả kết quả.");
  } finally {
    reader.releaseLock();
  }
}

function artifactBytes(artifact: Artifact) {
  const source = Uint8Array.from(atob(artifact.gzip_base64), (char) => char.charCodeAt(0));
  const raw = gunzipSync(source);
  if (raw.byteLength !== artifact.bytes) throw new Error("Kích thước dữ liệu tải xuống không khớp phiên chạy.");
  return raw;
}

function save(name: string, raw: Uint8Array, type: string) {
  const buffer = new ArrayBuffer(raw.byteLength);
  new Uint8Array(buffer).set(raw);
  const target = URL.createObjectURL(new Blob([buffer], { type }));
  const anchor = document.createElement("a");
  anchor.href = target;
  anchor.download = name;
  anchor.click();
  window.setTimeout(() => URL.revokeObjectURL(target), 2000);
}

export function download(artifact: Artifact) {
  const mime = artifact.name.endsWith(".csv") ? "text/csv;charset=utf-8"
    : artifact.name.endsWith(".json") ? "application/json"
    : artifact.name.endsWith(".png") ? "image/png"
    : artifact.name.endsWith(".html") ? "text/html;charset=utf-8"
    : artifact.name.endsWith(".log") ? "text/plain;charset=utf-8" : "text/markdown;charset=utf-8";
  save(artifact.name, artifactBytes(artifact), mime);
}

export function downloadZip(runId: string, artifacts: Artifact[]) {
  const archive = Object.fromEntries(artifacts.map((item) => [`${item.directory}/${item.name}`, artifactBytes(item)]));
  save(`DA301-${runId}.zip`, zipSync(archive), "application/zip");
}
