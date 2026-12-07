"use client";

import { useEffect, useRef, useState } from "react";
import {
  Activity, BarChart3, ChartNoAxesCombined, Check as CheckIcon, CheckCircle2, CircleAlert, Database,
  Download, FileSpreadsheet, FlaskConical, GitPullRequest, LoaderCircle, Play, UploadCloud,
} from "lucide-react";
import { Eda, Kpi, Quality, ReplayTable } from "../components/results";
import { BenchmarkForm, defaultBenchmark, ReviewPanel, ReviewHistory } from "../components/review";
import {
  catalog, download, downloadZip, streamAgent,
  type Artifact, type Catalog, type Check, type CheckName, type LogItem, type Mode, type RunResult, type Status,
  type Benchmark, type ReviewEvent, type ReviewRecord,
} from "../lib/agent";
import { amount, count, fileSize } from "../lib/format";

const skills = ["Chuẩn bị dữ liệu", "Khảo sát dữ liệu", "Tính KPI", "Chẩn đoán"];
const gates = ["Lược đồ nguồn", "Đối soát và chống nhân dòng", "Kiểm toán KPI và thống kê", "Giới hạn nghiệp vụ"];
const tabs = [
  { label: "Chất lượng dữ liệu", Icon: Database, id: "quality" },
  { label: "EDA & biểu đồ", Icon: BarChart3, id: "eda" },
  { label: "KPI & chẩn đoán", Icon: Activity, id: "kpi" },
  { label: "Kiểm thử trực tiếp", Icon: FlaskConical, id: "tests" },
] as const;

type Tab = (typeof tabs)[number]["id"];
type Job = "run" | CheckName;

function modeForFile(name: string, fallback: Mode): Mode {
  const lower = name.toLowerCase();
  if (lower.includes("replay")) return "replay";
  if (lower === "source_a.csv") return "replace-a";
  if (lower === "source_b.csv") return "replace-b";
  return fallback === "standard" ? "replace-a" : fallback;
}

function Mark({ status }: { status?: Status }) {
  if (status === "RUNNING") return <LoaderCircle className="spin text-blue-600" size={15} aria-label="Đang chạy" />;
  if (status === "PASS") return <CheckIcon className="text-emerald-700" size={15} aria-label="Pass" />;
  if (status === "STOP") return <CircleAlert className="text-red-700" size={15} aria-label="Cảnh báo dừng" />;
  return <span className="pending-dot" aria-label="Chờ" />;
}

function Log({ events, title = "Nhật ký thực thi" }: { events: LogItem[]; title?: string }) {
  const list = useRef<HTMLOListElement>(null);
  useEffect(() => {
    if (list.current) list.current.scrollTop = list.current.scrollHeight;
  }, [events]);
  return <div className="log">
    <p>{title}</p>
    <ol ref={list} aria-label={title} role="log">
      {events.length ? events.map((item, i) => {
        const message = item.kind === "skill" ? `Skill ${item.skill}: ${item.name} · ${item.status}`
          : item.kind === "gate" ? `Gate ${item.gate}: ${item.status}${item.message ? ` · ${item.message}` : ""}` : item.message;
        return <li key={i}><time>{amount(item.elapsed_seconds ?? 0)}s</time><span>{message}</span></li>;
      }) : <li className="text-slate-500">Log sẽ xuất hiện khi Agent chạy.</li>}
    </ol>
  </div>;
}

export default function WebAgent() {
  const [info, setInfo] = useState<Catalog | null>(null);
  const [service, setService] = useState<"checking" | "ready" | "offline">("checking");
  const [connectionAttempt, setConnectionAttempt] = useState(1);
  const [mode, setMode] = useState<Mode>("standard");
  const [file, setFile] = useState<File | null>(null);
  const [active, setActive] = useState<Job | null>(null);
  const [tab, setTab] = useState<Tab>("quality");
  const [result, setResult] = useState<RunResult | null>(null);
  const [downloads, setDownloads] = useState<Artifact[]>([]);
  const [runEvents, setRunEvents] = useState<LogItem[]>([]);
  const [testEvents, setTestEvents] = useState<LogItem[]>([]);
  const [checks, setChecks] = useState<Partial<Record<CheckName, Check>>>({});
  const [notice, setNotice] = useState("");
  const [runError, setRunError] = useState("");
  const [benchmark, setBenchmark] = useState<Benchmark>(defaultBenchmark);
  const [review, setReview] = useState<ReviewEvent | null>(null);
  const [token, setToken] = useState("");
  const [reviews, setReviews] = useState<ReviewRecord[]>([]);
  const controller = useRef<AbortController | null>(null);
  const connection = useRef<AbortController | null>(null);
  const busy = useRef(false);
  const uploadMax = info?.upload_max_bytes ?? 4_200_000;

  async function reconnect() {
    connection.current?.abort();
    const request = new AbortController();
    connection.current = request;
    setService("checking");
    setConnectionAttempt(1);
    setNotice("");
    try {
      const data = await catalog(request.signal, setConnectionAttempt);
      if (request.signal.aborted) return;
      setInfo(data);
      setService("ready");
    } catch (error) {
      if (request.signal.aborted) return;
      setService("offline");
      setNotice(error instanceof Error ? error.message : "Chưa kết nối được máy chủ xử lý. Hãy thử kết nối lại.");
    }
  }

  useEffect(() => {
    void reconnect();
    return () => { connection.current?.abort(); controller.current?.abort(); };
  }, []);

  function selectFile(incoming: File | undefined) {
    if (!incoming) return;
    if (!incoming.name.toLowerCase().endsWith(".csv") || incoming.size > uploadMax || incoming.size === 0) {
      setFile(null);
      setNotice("Chọn một tệp CSV có dữ liệu, tối đa 4,2 MB.");
      return;
    }
    setNotice("");
    setFile(incoming);
    setMode((current) => modeForFile(incoming.name, current));
  }

  async function execute(job: Job) {
    if (busy.current) return;
    if (job === "run" && mode !== "standard" && !file) {
      setNotice("Chọn tệp CSV trước khi bấm chạy.");
      return;
    }
    if (job === "run" && benchmark.mode === "manual" && Object.keys(defaultBenchmark.directions).some(key => !benchmark.values[key]?.trim() || !Number.isFinite(Number(benchmark.values[key])))) {
      setNotice("Nhập đủ mốc số hợp lệ cho cả 6 KPI trước khi chạy.");
      return;
    }
    busy.current = true;
    const request = new AbortController();
    controller.current = request;
    setActive(job);
    setNotice("");
    if (job === "run") setRunError("");
    const setLog = job === "run" ? setRunEvents : setTestEvents;
    setLog([]);
    if (job === "run") { setReview(null); setToken(""); setReviews([]); }
    if (job !== "run") {
      setChecks((previous) => ({ ...previous, [job]: undefined }));
    }
    let form: FormData | undefined;
    if (job === "run") {
      form = new FormData();
      form.set("mode", mode);
      form.set("benchmark", JSON.stringify(benchmark));
      if (mode !== "standard" && file) form.set("file", file, file.name);
    }
    const files: Artifact[] = [];
    try {
      await streamAgent(job === "run" ? "/api/run" : `/api/checks/${job}`, (event) => {
        if (event.kind === "session") setToken(event.token);
        else if (event.kind === "review") { setReview(event); setNotice(""); }
        else if (event.kind === "reviewed") {
          setReview(null);
          setReviews(previous => [...previous, event]);
          setLog(previous => [...previous, { kind: "log", message: `Duyệt giai đoạn ${event.stage}: ${event.reviewer} · ${event.decision}` }]);
        }
        else if (event.kind === "artifact") files.push(event);
        else if (event.kind === "result") {
          setResult(event);
          setDownloads(files.slice());
          setService("ready");
        } else if (event.kind === "check") {
          setChecks((previous) => ({ ...previous, [event.check]: event }));
          setService("ready");
        } else {
          setLog((previous) => [...previous, event]);
          if (event.kind === "error") {
            const message = event.message.includes("đang xử lý một lượt khác")
              ? "Máy chủ đang có một phiên khác chạy hoặc chờ duyệt. Mở tab của phiên đó để duyệt tiếp hoặc bấm Hủy phiên, rồi chạy lại tại đây. Nếu tab đó đã đóng, phiên chờ sẽ tự hết hạn sau tối đa 15 phút."
              : event.message;
            setNotice(message);
            if (job === "run") setRunError(message);
          }
        }
      }, request.signal, form);
    } catch (error) {
      if (!request.signal.aborted) {
        const message = error instanceof TypeError ? "Mất kết nối với máy chủ xử lý. Kiểm tra lại kết nối rồi chạy lại; kết quả thành công trước đó vẫn được giữ." : error instanceof Error ? error.message : "Không thể kết nối với Agent.";
        setNotice(message);
        if (job === "run") setRunError(message);
        setLog((previous) => [...previous, { kind: "error", message }]);
        if (error instanceof TypeError) setService("offline");
      }
    } finally {
      busy.current = false;
      setReview(null);
      if (!request.signal.aborted) setActive(null);
    }
  }

  let stopped = false;
  const skillStates = new Map<number, { status: Status; seconds?: number }>();
  const gateStates = new Map<number, Status>();
  for (const event of runEvents) {
    if (event.kind === "skill") skillStates.set(event.skill, { status: event.status, seconds: event.seconds });
    if (event.kind === "gate") {
      gateStates.set(event.gate, event.status);
      if (event.status === "STOP") stopped = true;
    }
    if (event.kind === "error") stopped = true;
  }
  if (stopped) {
    for (const [id, state] of skillStates) {
      if (state.status === "RUNNING") skillStates.set(id, { status: "STOP" });
    }
  }
  const apiStatus = service === "ready" ? "API sẵn sàng" : service === "offline" ? "Máy chủ chưa kết nối" : "Đang kết nối máy chủ";
  const resultStatus = active === "run" ? review ? "Chờ con người duyệt" : "Đang chạy" : stopped ? "Lượt gần nhất dừng" : result ? "Hoàn tất · đã duyệt" : "Chờ chạy";
  const replayCheck = checks.replay?.check === "replay" ? checks.replay : undefined;
  const missingCheck = checks["missing-column"]?.check === "missing-column" ? checks["missing-column"] : undefined;
  const executiveFile = downloads.find((item) => item.name === "FINAL_EXECUTIVE_REPORT.html");
  const kpiFile = downloads.find((item) => item.name === "kpi_summary.csv");

  return <>
    <header className="site-header">
      <div className="mx-auto flex max-w-[1450px] items-center justify-between gap-4 px-5 py-3 md:px-8">
        <div className="flex items-center gap-3">
          <div className="brand-icon"><ChartNoAxesCombined size={22} strokeWidth={2.2} aria-hidden /></div>
          <div><p className="text-sm font-bold tracking-tight text-white">Tươi Mỗi Ngày</p>
            <p className="text-xs text-blue-200">Không gian phân tích bán hàng</p></div>
        </div>
        <span className={`api-state ${service}`}><i aria-hidden />{apiStatus}</span>
      </div>
    </header>
    <main className="mx-auto max-w-[1450px] px-5 pb-14 md:px-8">
      <div className="page-intro">
        <p className="eyebrow">DA301 <span className="intro-dot" /> Đề 07 · Dữ liệu năm 2025</p>
        <h1>Hiệu quả bán hàng và rủi ro hạn sử dụng</h1>
        <p>Chạy dữ liệu lịch sử qua 4 Skill Python, theo dõi các chốt kiểm tra và xem kết quả theo phiên.</p>
        <p className="mt-3 text-sm text-slate-600">Lần đầu sử dụng: chọn <strong>Bộ chuẩn Đề 07</strong>, đặt mốc KPI, bấm <strong>Chạy Agent</strong> rồi xem và duyệt tại 4 điểm dừng. Sau điểm duyệt cuối, xem kết quả và tải báo cáo. Bộ chuẩn đã có đủ dữ liệu.</p>
        <div className="intro-flow" aria-label="Cách sử dụng"><div><span>01</span><p><b>Chọn dữ liệu</b><small>Bộ đề chuẩn hoặc CSV của bạn</small></p></div><div><span>02</span><p><b>Đặt mốc & chạy</b><small>So sánh 6 KPI theo mục tiêu</small></p></div><div><span>03</span><p><b>Duyệt & nhận báo cáo</b><small>Kiểm tra tại 4 điểm quyết định</small></p></div></div>
      </div>

      {notice && <div className="notice mb-5" role="alert"><CircleAlert size={19} aria-hidden /><span>{notice}</span></div>}
      {service === "checking" && <div className="notice mb-5" role="status"><span>Đang kiểm tra máy chủ · lần {connectionAttempt}/4. Nếu phản hồi chậm, hệ thống sẽ tự thử lại và báo kết quả.</span><button type="button" className="secondary" onClick={reconnect}>Thử kết nối lại</button></div>}
      {service === "offline" && <div className="notice mb-5"><span>Máy chủ xử lý chưa kết nối. Bạn có thể thử lại mà không cần tải lại trang.</span><button type="button" className="secondary" onClick={reconnect}>Thử kết nối lại</button></div>}

      <div className="workflow-grid">
        <section className="panel setup-panel">
          <div className="flex items-start gap-3">
            <span className="section-icon"><Database size={18} aria-hidden /></span>
            <div><h2>Nguồn dữ liệu</h2><p className="section-intro mb-0">Bộ đề chuẩn hoặc một tệp CSV cho phiên kiểm tra.</p></div>
          </div>
          <fieldset className="mt-5 grid gap-2 sm:grid-cols-2" disabled={!!active}>
            <legend className="sr-only">Chọn nguồn dữ liệu</legend>
            <label className={`source-option ${mode === "standard" ? "selected" : ""}`}>
              <input type="radio" name="source" checked={mode === "standard"} onChange={() => setMode("standard")} />
              <div><b>Bộ chuẩn Đề 07</b><small>{count(info?.datasets[0]?.history_rows ?? 48480)} dòng · 2025</small></div>
            </label>
            <label className={`source-option ${mode !== "standard" ? "selected" : ""}`}>
              <input type="radio" name="source" checked={mode !== "standard"} onChange={() => setMode(file ? modeForFile(file.name, "replace-a") : "replace-a")} />
              <div><b>Tải lên CSV</b><small>Thay một nguồn hoặc thử replay</small></div>
            </label>
          </fieldset>
          {mode !== "standard" && <div className="mt-4 space-y-3">
            <label className="block text-[13px] font-semibold" htmlFor="upload-mode">Dùng CSV cho</label>
            <select id="upload-mode" value={mode} disabled={!!active} onChange={(e) => setMode(e.target.value as Mode)}>
              <option value="replace-a">Thay source_A.csv · cột chuẩn</option>
              <option value="replace-b">Thay source_B.csv · cột src_</option>
              <option value="replay">Replay · cột chuẩn, trạng thái riêng</option>
            </select>
            <p className="text-xs leading-5 text-slate-600">{mode === "replace-a" ? "Nguồn A cần đủ 24.000 dòng dữ liệu và 12 cột chuẩn. Các bảng còn lại dùng bộ Đề 07 có sẵn." : mode === "replace-b" ? "Nguồn B cần đủ 24.480 dòng dữ liệu, tên cột có tiền tố src_. Các bảng còn lại dùng bộ Đề 07 có sẵn." : "Replay dùng cột chuẩn và chỉ cập nhật bản sao kiểm thử; KPI lịch sử 2025 được giữ riêng."}</p>
            <label className="dropzone"
              onDragOver={(event) => event.preventDefault()}
              onDrop={(event) => { event.preventDefault(); if (!active) selectFile(event.dataTransfer.files[0]); }}>
              <UploadCloud size={19} aria-hidden />
              <span>{file ? `${file.name} · ${fileSize(file.size)}` : "Chọn hoặc thả một tệp CSV (tối đa 4,2 MB)"}</span>
              <input aria-label="Chọn tệp CSV" type="file" accept=".csv,text/csv" disabled={!!active}
                onChange={(e) => selectFile(e.target.files?.[0])} />
            </label>
          </div>}
          <BenchmarkForm value={benchmark} onChange={setBenchmark} disabled={!!active} />
          <div className="mt-5 flex flex-wrap items-center gap-3">
            <button className="primary" type="button" disabled={!!active || service !== "ready"} onClick={() => execute("run")}>
              {active === "run" ? <LoaderCircle size={17} className="spin" aria-hidden /> : <Play size={17} fill="currentColor" aria-hidden />}
              Chạy Agent (4 Skills)
            </button>
            {active === "run" && <button className="secondary" onClick={() => { controller.current?.abort(); setActive(null); setReview(null); setNotice("Đã hủy phiên. Thay cấu hình hoặc nguồn rồi chạy lại."); setRunEvents(previous => [...previous, { kind: "error", message: "Người dùng hủy phiên." }]); }}>Hủy phiên</button>}
          </div>
          {runError && <div className="notice mt-3" role="alert" aria-label="Lỗi lượt chạy"><CircleAlert size={19} aria-hidden /><span><b>Lượt chạy chưa hoàn tất.</b> {runError} {result ? "Kết quả thành công trước đó vẫn được giữ." : "Chưa có kết quả mới để tải."}</span></div>}
          {active === "run" && <p className="mt-3 text-sm" role="status">{review ? `Phiên đang chờ bạn duyệt bước ${review.stage}/4 ở bảng duyệt bên dưới.` : "Agent đang xử lý. Tiến trình và nhật ký sẽ cập nhật; mỗi giai đoạn hoàn tất sẽ dừng để bạn duyệt."}</p>}
          {service === "checking" && <p className="mt-3 text-xs text-slate-500">Đang kết nối máy chủ xử lý, vui lòng chờ trước khi chạy.</p>}
        </section>

        <section className="panel progress-panel" aria-label="Tiến trình phiên chạy">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3"><span className="section-icon"><GitPullRequest size={18} aria-hidden /></span><h2>Tiến trình Agent</h2></div>
            <span className={`run-state ${stopped ? "stopped" : result && active !== "run" ? "done" : ""}`}>{resultStatus}</span>
          </div>
          <div className="execution-grid">
            <div><h3>4 Skills</h3><ol>
              {skills.map((name, i) => {
                const state = skillStates.get(i + 1);
                return <li key={name}><Mark status={state?.status} /><span>{name}</span>{state?.seconds !== undefined && <time>{amount(state.seconds)}s</time>}</li>;
              })}
            </ol></div>
            <div><h3>Chốt kiểm tra</h3><ol>
              {gates.map((name, i) => {
                const state = gateStates.get(i + 1);
                return <li key={name}><Mark status={state} /><span>{name}</span>{state && <small className={state === "STOP" ? "text-red-700" : "text-emerald-700"}>{state === "STOP" ? "Dừng" : "Pass"}</small>}</li>;
              })}
            </ol></div>
          </div>
          <Log events={runEvents} />
          <p className="mt-3 text-sm">Kiểm tra tự động PASS chưa phải người duyệt chấp thuận. Mỗi giai đoạn hoàn tất sẽ dừng ở bảng duyệt bên dưới.</p>
        </section>
      </div>
      {review && token && <ReviewPanel key={`${token}-${review.stage}`} event={review} token={token} onError={setNotice} />}
      <ReviewHistory records={reviews} />

      <section className="workspace mt-5" aria-label="Kết quả và kiểm thử">
        <div role="tablist" aria-label="Nội dung Agent" className="tabs">
          {tabs.map(({ label, Icon, id }, index) => <button key={id} id={`tab-${id}`} role="tab" type="button"
            aria-controls={`panel-${id}`} aria-selected={tab === id} tabIndex={tab === id ? 0 : -1}
            onKeyDown={(event) => {
              if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
              event.preventDefault();
              const next = event.key === "Home" ? 0 : event.key === "End" ? tabs.length - 1
                : (index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
              setTab(tabs[next].id);
              document.getElementById(`tab-${tabs[next].id}`)?.focus();
            }}
            onClick={() => setTab(id)}><Icon size={17} aria-hidden />{label}</button>)}
        </div>
        <div id={`panel-${tab}`} role="tabpanel" aria-labelledby={`tab-${tab}`} className="workspace-body" tabIndex={0}>
          {tab === "tests" ? <div className="space-y-5">
            <section><h2>Kiểm thử trên bộ chuẩn</h2>
              <p className="section-intro">Mỗi ca chạy trên bản sao nguồn và kết quả riêng.</p>
              <div className="grid gap-3 md:grid-cols-2">
                <div className="test-panel"><h3>Replay hai lượt</h3>
                  <p>Kiểm tra bộ khóa và doanh thu sau khi nạp lại cùng lô.</p>
                  <button className="secondary" type="button" disabled={!!active} onClick={() => execute("replay")}>
                    {active === "replay" ? <LoaderCircle size={17} className="spin" aria-hidden /> : <Play size={16} aria-hidden />}Chạy test replay
                  </button>
                  {replayCheck && <div className="fact mt-3"><CheckCircle2 size={17} aria-hidden />PASS · {count(replayCheck.second.unique)} khóa duy nhất</div>}
                </div>
                <div className="test-panel"><h3>CSV thiếu cột</h3>
                  <p>Bỏ cột unit_price và so sánh SHA-256 của các tệp hợp lệ.</p>
                  <button className="secondary" type="button" disabled={!!active} onClick={() => execute("missing-column")}>
                    {active === "missing-column" ? <LoaderCircle size={17} className="spin" aria-hidden /> : <Play size={16} aria-hidden />}Chạy test thiếu cột
                  </button>
                  {missingCheck && <div className="fact mt-3"><CheckCircle2 size={17} aria-hidden />PASS · Gate 1 dừng, {missingCheck.unchanged_files} tệp khớp SHA-256</div>}
                </div>
              </div>
            </section>
            {replayCheck && <ReplayTable evidence={replayCheck} />}
            {missingCheck && <p className="text-sm text-slate-600">{missingCheck.message}</p>}
            <Log events={testEvents} title="Nhật ký kiểm thử trực tiếp" />
          </div> : !result ? <div className="empty">
            <span className="section-icon"><FileSpreadsheet size={22} aria-hidden /></span>
            <h2>{active === "run" ? "Đang xử lý dữ liệu" : "Chưa có kết quả phân tích"}</h2>
            <p>{active === "run" ? "Xem tiến trình và các chốt kiểm tra phía trên." : "Chọn nguồn và bấm Chạy Agent để xem bảng kết quả."}</p>
          </div> : <>
            {(active === "run" || stopped) && <p className="notice mb-4">{active === "run" ? "Đang chạy dữ liệu mới." : "Lượt chạy mới chưa hoàn tất."} Các kết quả và tệp bên dưới vẫn thuộc phiên thành công trước đó: {result.run_id}, {result.input_label}.</p>}
            <p className="mb-4 text-xs text-slate-500">Phiên {result.run_id} · {result.input_label} · {amount(result.elapsed_seconds)} giây</p>
            {tab === "quality" && <Quality run={result} />}
            {tab === "eda" && <Eda run={result} />}
            {tab === "kpi" && <Kpi run={result} />}
          </>}
        </div>
      </section>

      {result && <section className="panel mt-5" aria-labelledby="downloads">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <span className="section-icon"><Download size={19} aria-hidden /></span>
            <div><h2 id="downloads">Tải kết quả phiên {result.run_id}</h2><p className="section-intro mb-0">{downloads.length} tệp: toàn bộ bảng CSV, báo cáo Markdown/HTML, biểu đồ và bằng chứng kiểm tra.</p></div>
          </div>
          <button type="button" className="secondary" onClick={() => {
            try { downloadZip(result.run_id, downloads); } catch { setNotice("Không tạo được gói kết quả của phiên này."); }
          }}><Download size={15} aria-hidden />Tải gói kết quả ZIP</button>
        </div>
        <p className="mt-3 text-sm text-slate-600">Báo cáo điều hành được tạo từ số liệu của phiên này. Giải nén ZIP và mở reports/FINAL_EXECUTIVE_REPORT.html để đọc hoặc in. download_manifest.json ghi danh mục và mã SHA-256 của các tệp. Tải gói trước khi tải lại trang.</p>
        <div className="mt-4 flex flex-wrap gap-3">
          {executiveFile && <button className="secondary" type="button" onClick={() => { try { download(executiveFile); } catch { setNotice("Không tải được báo cáo của phiên này."); } }}><Download size={16} aria-hidden />Tải báo cáo điều hành (HTML)</button>}
          {kpiFile && <button className="secondary" type="button" onClick={() => { try { download(kpiFile); } catch { setNotice("Không tải được bảng KPI của phiên này."); } }}><Download size={16} aria-hidden />Tải bảng KPI chính (CSV)</button>}
        </div>
        <details className="mt-3"><summary>Tất cả bảng và bằng chứng của phiên chạy</summary>
        <ul className="downloads mt-4">
          {downloads.filter((artifact) => artifact.directory !== "charts").map((artifact) => <li key={artifact.name}><button type="button" className="secondary"
            aria-label={`Tải ${artifact.name}`}
            onClick={() => { try { download(artifact); } catch { setNotice("Không giải nén được tệp kết quả của phiên này."); } }}>
            <Download size={15} aria-hidden />{artifact.name}<small>{fileSize(artifact.bytes)}</small>
          </button></li>)}
        </ul>
        </details>
      </section>}
    </main>
  </>;
}
