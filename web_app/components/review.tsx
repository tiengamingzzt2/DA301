"use client";

import { useEffect, useRef, useState } from "react";
import { Check, CheckCircle2, ChevronDown, FileCheck2, Maximize2, ShieldCheck, X } from "lucide-react";
import type { Benchmark, Insight, ReviewEvent, ReviewRecord, Support } from "../lib/agent";
import { submitReview } from "../lib/agent";
import { GridTable } from "./table";
import { amount, percent } from "../lib/format";

export const metricLabels: Record<string, string> = { revenue: "Doanh thu", gross_profit: "Lợi nhuận gộp", gross_margin: "Biên gộp (%)", aov: "AOV (VNĐ/đơn)", target_attainment: "Hoàn thành chỉ tiêu (%)", near_share: "Bán cận hạn (%)" };
const insightLabels: Record<string, string> = { distribution: "Phân phối doanh thu", monthly: "Xu hướng theo tháng", shelf: "Hạn sử dụng và giảm giá", groups: "So sánh nhóm hàng", categories: "Đóng góp theo nhóm hàng", stores: "Đóng góp theo cửa hàng", near: "So sánh nhóm cận hạn" };
const chartInfo: Record<string, { title: string; subtitle: string; insight: string }> = {
  "01_revenue_distribution.png": { title: "Phân phối doanh thu", subtitle: "Mức phân tán và các giao dịch ngoại lai", insight: "distribution" },
  "02_monthly_trend.png": { title: "Xu hướng bán hàng", subtitle: "Doanh thu và lợi nhuận gộp theo tháng", insight: "monthly" },
  "03_group_comparison.png": { title: "Hiệu quả nhóm hàng", subtitle: "So sánh quy mô doanh thu và lợi nhuận", insight: "groups" },
  "04_shelf_life_vs_discount.png": { title: "Hạn sử dụng và giảm giá", subtitle: "Mối liên hệ giữa ngày còn hạn và mức giảm giá", insight: "shelf" },
  "05_gp_waterfall_q3_q4.png": { title: "Biến động lợi nhuận gộp", subtitle: "Đóng góp vào thay đổi giữa Q3 và Q4", insight: "categories" },
  "06_near_expiry_comparison.png": { title: "Hiệu quả bán cận hạn", subtitle: "So sánh giao dịch cận hạn và bình thường", insight: "near" },
};
const tableLabels: Record<string, string> = { quality_before: "Chất lượng dữ liệu nguồn", quarantine: "Dòng cần cách ly", duplicates: "Bản dư lặp", eda_summary_stats: "Thống kê mô tả", eda_monthly_trend: "Xu hướng theo tháng", benchmark_comparison: "KPI so với mốc đã chọn", kpi_summary: "Tổng hợp KPI", gp_variance_by_category: "Đóng góp theo nhóm hàng", gp_variance_by_store_region: "Đóng góp theo cửa hàng", near_expiry_comparison: "So sánh nhóm cận hạn" };
export const defaultBenchmark: Benchmark = { mode: "period", current: "Q4-2025", reference: "Q3-2025", values: {}, directions: Object.fromEntries(Object.keys(metricLabels).map(key => [key, key === "near_share" ? "lower" : "higher"])) };

export function BenchmarkForm({ value, onChange, disabled }: { value: Benchmark; onChange: (v: Benchmark) => void; disabled: boolean }) {
  return <fieldset className="benchmark mt-5 space-y-3" disabled={disabled}>
    <legend className="font-semibold">Mốc so sánh KPI trước khi chạy</legend>
    <p className="text-xs text-slate-600">Chọn mốc và chiều đánh giá cho đủ 6 KPI. Cấu hình được giữ cố định trong phiên; muốn sửa hãy dừng và chạy lại.</p>
    <label className="block">Cách so sánh<select aria-label="Cách so sánh KPI" value={value.mode} onChange={e => onChange({ ...value, mode: e.target.value as Benchmark["mode"], current: "Q4-2025", reference: "Q3-2025" })}><option value="period">So với quý khác</option><option value="manual">So với mốc mục tiêu tự nhập</option></select></label>
    <label className="block">Kỳ đánh giá<select aria-label="Kỳ đánh giá KPI" value={value.current} onChange={e => onChange({ ...value, current: e.target.value, reference: e.target.value === "Q3-2025" ? "Q4-2025" : "Q3-2025" })}><option>Q4-2025</option><option>Q3-2025</option>{value.mode === "manual" && <option value="2025">Cả năm 2025</option>}</select></label>
    {value.mode === "period" && <p className="text-sm">Mốc tham chiếu: <b>{value.reference}</b> · hai quý cùng độ dài. Chênh lệch chưa điều chỉnh mùa vụ.</p>}
    {Object.entries(metricLabels).map(([key, label]) => <div className="benchmark-row" key={key}>
      <label>{label}{value.mode === "manual" && <input aria-label={`Mốc ${label}`} required type="number" step="any" value={value.values[key] === undefined ? "" : String(Number(value.values[key]) * (label.includes("(%)") ? 100 : 1))} onChange={e => onChange({ ...value, values: { ...value.values, [key]: e.target.value === "" ? "" : String(Number(e.target.value) / (label.includes("(%)") ? 100 : 1)) } })} />}</label>
      <select aria-label={`Chiều mục tiêu ${label}`} value={value.directions[key]} onChange={e => onChange({ ...value, directions: { ...value.directions, [key]: e.target.value as "higher" | "lower" } })}><option value="higher">Cao hơn hoặc bằng là đạt</option><option value="lower">Thấp hơn hoặc bằng là đạt</option></select>
    </div>)}
    <p className="text-xs text-slate-600">Tỷ lệ nhập theo %, ví dụ 20 nghĩa là 20%. Tỷ trọng cận hạn mặc định thấp hơn là đạt; cần xem cùng biên gộp và chính sách kinh doanh. Chỉ tiêu gốc targets.csv vẫn được tính riêng.</p>
  </fieldset>;
}

export function InsightCard({ insight }: { insight?: Insight }) {
  if (!insight) return null;
  return <div className="insight space-y-2 text-sm"><p><b>Quan sát:</b> {insight.evidence}</p><p><b>Ý nghĩa:</b> {insight.meaning}</p><p><b>Đề xuất:</b> {insight.action}</p><p className="text-xs text-slate-500"><b>Giới hạn:</b> {insight.limitation}</p></div>;
}

export function BenchmarkResults({ support }: { support?: Support | null }) {
  if (!support?.comparisons.length) return null;
  const value = (v: string | null, unit: string) => v === null ? "NA" : unit === "%" ? percent(v) : amount(v);
  return <section className="space-y-4"><h3>Mức đạt mốc KPI đã chọn</h3>
    <p className="text-sm">Kỳ {support.config.current} · mốc {support.config.mode === "period" ? support.config.reference : "mục tiêu tự nhập"}. Đạt mốc là đánh giá kinh doanh; kiểm tra kỹ thuật PASS là điều kiện riêng.</p>
    <GridTable label="So sánh KPI với mốc đã chọn" labels={["KPI", "Thực tế", "Mốc", "Chênh lệch", "Thay đổi tương đối", "Đánh giá"]} rows={support.comparisons.map(c => [c.name, value(c.actual, c.unit), value(c.baseline, c.unit), c.delta === null ? "NA" : c.unit === "%" ? `${amount(Number(c.delta) * 100)} điểm %` : amount(c.delta), c.relative_change === null ? "NA (mốc ≤ 0 hoặc thiếu)" : percent(c.relative_change), c.outcome])} />
    <div className="grid gap-3 lg:grid-cols-2">{support.comparisons.map(c => <article className="insight" key={c.metric}><h4 className="font-semibold">{c.name} · {c.outcome}</h4><p className="text-sm mt-2">{c.interpretation}</p><InsightCard insight={c} /></article>)}</div>
  </section>;
}

export function ReviewPanel({ event, token, onError }: { event: ReviewEvent; token: string; onError: (message: string) => void }) {
  const [reviewer, setReviewer] = useState("");
  const [note, setNote] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");
  const [expandedChart, setExpandedChart] = useState<{ name: string; src: string } | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => { heading.current?.focus(); }, []);
  useEffect(() => {
    const element = dialog.current;
    if (expandedChart && element && !element.open) element.showModal();
    return () => { if (element?.open) element.close(); };
  }, [expandedChart]);
  function showError(message: string) { setError(message); onError(message); }
  async function decide(decision: string) {
    if (reviewer.trim().length < 2 || (decision !== "approve" && !note.trim())) { showError("Nhập tên người duyệt (ít nhất 2 ký tự); yêu cầu sửa hoặc từ chối cần có lý do."); return; }
    setError("");
    setSending(true);
    try { await submitReview(token, { stage: event.stage, reviewer, note, decision }); }
    catch (error) { setSending(false); showError(error instanceof Error ? error.message : "Không gửi được quyết định."); }
  }
  const p = event.preview;
  return <section className="panel review-panel mt-5 space-y-4" aria-label="Điểm duyệt của con người" aria-live="polite">
    <div className="review-heading"><div><p className="eyebrow"><FileCheck2 size={14} aria-hidden /> Điểm duyệt của bạn</p><h2 ref={heading} tabIndex={-1}>Chờ duyệt {event.stage}/4 · {p.title}</h2><p className="section-intro">Xem số liệu và diễn giải, sau đó đưa ra quyết định ở cuối mục này.</p></div><span className="review-badge"><ShieldCheck size={16} aria-hidden /> Kỹ thuật đạt</span></div>
    <ol className="review-steps" aria-label="Bốn giai đoạn duyệt">{["Dữ liệu", "Khảo sát EDA", "KPI & mốc", "Báo cáo"].map((name, i) => <li key={name} className={i + 1 === event.stage ? "current" : i + 1 < event.stage ? "complete" : ""} aria-current={i + 1 === event.stage ? "step" : undefined}><span>{i + 1 < event.stage ? <Check size={14} aria-hidden /> : String(i + 1).padStart(2, "0")}</span>{name}</li>)}</ol>
    <p className="review-guidance"><CheckCircle2 size={17} aria-hidden /><span><b>Kiểm tra kỹ thuật: ĐẠT.</b> Phiên đang chờ bạn duyệt, chưa tự chuyển bước. Thời hạn mỗi điểm duyệt: {event.timeout_seconds / 60} phút.</span></p>
    {p.summary && <p className="text-sm">Nguồn {String(p.summary.raw)} = sạch {String(p.summary.clean)} + cách ly {String(p.summary.quarantine)} + bản dư {String(p.summary.duplicates)}. Sai lệch doanh thu sau nối: {String(p.summary.join_delta)} VNĐ. Cần xem các dòng bị loại trước khi chấp nhận phạm vi phân tích.</p>}
    {p.replay && <p className="text-sm">Replay đã kiểm tra hai lượt: {p.replay.first.after} → {p.replay.second.after} khóa, tập khóa {p.replay.same_keys ? "trùng khớp" : "KHÔNG KHỚP"}. KPI lịch sử giữ phạm vi riêng.</p>}
    {event.stage === 3 && <BenchmarkResults support={p.support} />}
    {event.stage === 4 && <details><summary>Xem lại KPI và mốc đã duyệt ở giai đoạn 3</summary><BenchmarkResults support={p.support} /></details>}
    <div className="evidence-section"><div className="section-label"><span>Bảng bằng chứng</span><small>{p.tables.length} bảng · bấm để xem chi tiết</small></div>{p.tables.map(t => <details className="evidence-fold" key={t.name} open={t.name === "quality_before"}><summary><span>{tableLabels[t.name] ?? t.name}<small>{amount(t.total_rows)} dòng</small></span><ChevronDown size={16} aria-hidden /></summary><div className="evidence-content"><p className="text-xs mb-3 text-slate-500">Xem trước {t.rows.length}/{amount(t.total_rows)} dòng · {t.name}.csv. Bản đầy đủ và SHA-256 có trong gói kết quả sau duyệt.</p><GridTable label={`Xem trước ${t.name}`} labels={Object.keys(t.rows[0] ?? {})} rows={t.rows.map(row => Object.values(row))} /></div></details>)}</div>
    {p.charts.length > 0 && <section className="review-charts"><div className="section-label"><span>Đọc biểu đồ, hiểu số liệu</span><small>{p.charts.length} biểu đồ · có thể phóng to</small></div><div className="review-chart-grid">{p.charts.map((c, index) => { const info = chartInfo[c.name]; const insight = info && p.support?.insights[info.insight]; return <article className="review-chart-card" key={c.name}><div className="review-chart-heading"><span className="chart-number">{String(index + 1).padStart(2, "0")}</span><div><h3>{info?.title ?? c.name}</h3><p>{info?.subtitle ?? "Biểu đồ từ dữ liệu của phiên"}</p></div><button className="chart-zoom" type="button" aria-label={`Phóng to ${info?.title ?? c.name}`} onClick={() => setExpandedChart(c)}><Maximize2 size={17} /></button></div><figure><button className="chart-preview" type="button" aria-label={`Xem lớn ${info?.title ?? c.name}`} onClick={() => setExpandedChart(c)}><img src={c.src} alt={`Xem trước ${c.name}`} /></button><figcaption>{c.name}</figcaption></figure>{insight && <InsightCard insight={insight} />}</article>; })}</div></section>}
    {p.support && event.stage !== 3 && Object.keys(p.support.insights).some(key => !p.charts.some(c => chartInfo[c.name]?.insight === key)) && <details className="evidence-fold"><summary>Phân tích bổ sung<ChevronDown size={16} aria-hidden /></summary><div className="grid gap-3 lg:grid-cols-2 evidence-content">{Object.entries(p.support.insights).filter(([key]) => !p.charts.some(c => chartInfo[c.name]?.insight === key) && (event.stage === 2 || ["categories", "stores", "near"].includes(key))).map(([key, item]) => <article key={key}><h4 className="font-semibold">{insightLabels[key] ?? key}</h4><InsightCard insight={item} /></article>)}</div></details>}
    {p.report && <details><summary>Đọc toàn bộ báo cáo dự thảo trước khi công bố</summary><pre className="review-report">{p.report}</pre></details>}
    <div className="review-decision"><div className="section-label"><span>Quyết định của người duyệt</span><small>Bước {event.stage} / 4</small></div><p className="text-sm text-slate-600 mb-4">“Yêu cầu sửa” và “Từ chối” dừng phiên để bạn điều chỉnh và chạy lại. Kết quả thành công trước vẫn được giữ.</p>
    {error && <p className="notice" role="alert">{error}</p>}
    <div className="grid gap-3 sm:grid-cols-2"><label>Người duyệt<input aria-label="Người duyệt" maxLength={100} list="reviewers" value={reviewer} onChange={e => setReviewer(e.target.value)} disabled={sending} placeholder="Nhập hoặc chọn họ tên" /></label><datalist id="reviewers"><option>Nguyễn Bắc Việt Tiến</option><option>Cung Gia Khánh</option><option>Đỗ Duy Trường</option></datalist><label>Nhận xét / lý do<textarea aria-label="Nhận xét duyệt" maxLength={2000} value={note} onChange={e => setNote(e.target.value)} disabled={sending} /></label></div>
    <p className="text-xs text-slate-500">Tên do bạn khai báo, chưa có xác thực tài khoản. Biên bản lưu người duyệt, quyết định, thời gian và SHA-256 của bằng chứng.</p>
    <div className="review-actions"><button disabled={sending} className="primary" onClick={() => decide("approve")}><Check size={16} aria-hidden />Duyệt và tiếp tục</button><button disabled={sending} className="secondary" onClick={() => decide("revise")}>Yêu cầu sửa</button><button disabled={sending} className="secondary danger-action" onClick={() => decide("reject")}>Từ chối và dừng</button></div></div>
    <dialog ref={dialog} className="chart-dialog" onCancel={() => setExpandedChart(null)} onClose={() => setExpandedChart(null)} aria-label={expandedChart ? `Biểu đồ ${chartInfo[expandedChart.name]?.title ?? expandedChart.name}` : "Biểu đồ phóng to"}>{expandedChart && <><div className="dialog-heading"><h3>{chartInfo[expandedChart.name]?.title ?? expandedChart.name}</h3><button type="button" className="secondary" onClick={() => setExpandedChart(null)} aria-label="Đóng biểu đồ"><X size={18} /></button></div><img src={expandedChart.src} alt={chartInfo[expandedChart.name]?.title ?? expandedChart.name} /><p>{expandedChart.name} · Xem trước bằng chứng của phiên</p></>}</dialog>
  </section>;
}

export function ReviewHistory({ records }: { records: ReviewRecord[] }) {
  if (!records.length) return null;
  return <details className="panel mt-5"><summary>Biên bản duyệt · {records.length}/4 điểm</summary><GridTable label="Biên bản duyệt" labels={["Giai đoạn", "Người duyệt", "Quyết định", "Thời gian", "Nhận xét"]} rows={records.map(r => [r.stage, r.reviewer, r.decision === "approve" ? "Đã duyệt" : r.decision === "revise" ? "Yêu cầu sửa" : "Từ chối", new Date(r.at_utc).toLocaleString("vi-VN"), r.note || "—"])} /><button className="secondary mt-3" onClick={() => { const url = URL.createObjectURL(new Blob([JSON.stringify(records, null, 2)], { type: "application/json" })); const link = document.createElement("a"); link.href = url; link.download = "human_review.json"; link.click(); window.setTimeout(() => URL.revokeObjectURL(url), 2000); }}>Tải biên bản duyệt hiện tại</button></details>;
}
