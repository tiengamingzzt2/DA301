"use client";

import type { ReactNode } from "react";
import {
  Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer,
  Tooltip, XAxis, YAxis,
} from "recharts";
import type { CsvRow, RunResult, Insight } from "../lib/agent";
import { InsightCard } from "./review";
import { amount, category, count } from "../lib/format";

const blue = "#215bec";
const green = "#008278";
const red = "#c44d36";
const axis = { fill: "#52647b", fontSize: 11 };
const grid = "#e8edf5";
const margin = { left: 4, right: 14, top: 12, bottom: 2 };
const tooltip = { borderRadius: 12, borderColor: "#dce5f2", fontSize: 12 };
const moneyInMillion = (value: number) => `${amount(value / 1_000_000)} tr`;

function Chart({ title, unit, children, insight }: { title: string; unit: string; children: ReactNode; insight?: Insight }) {
  return <figure className="chart-panel">
    <figcaption className="mb-3">
      <h3 className="text-[15px] font-semibold text-slate-900">{title}</h3>
      <p className="mt-1 text-xs text-slate-500">{unit}</p>
    </figcaption>
    <div className="h-[252px] min-w-0">{children}</div>
    <InsightCard insight={insight} />
  </figure>;
}

export function EdaPlots({ run }: { run: RunResult }) {
  const monthly = run.tables.eda_monthly.map((row) => ({
    month: row.month.slice(5), revenue: Number(row.revenue), profit: Number(row.gross_profit),
  }));
  const shelf = run.tables.eda_shelf.map((row) => ({
    days: Number(row.shelf_days_remaining), median: Number(row.median) * 100,
    mean: Number(row.mean) * 100, observations: Number(row.n),
  }));
  const categorySales = run.tables.eda_categories.map((row) => ({
    name: category[row.category] ?? row.category, revenue: Number(row.revenue), profit: Number(row.gross_profit),
  }));

  return <div className="grid gap-4 xl:grid-cols-2">
    <Chart title="Phân phối doanh thu giao dịch" unit="Giao dịch hoàn tất · doanh thu mỗi giao dịch (nghìn VNĐ)" insight={run.support?.insights.distribution}>
      <ResponsiveContainer minWidth={0}>
        <BarChart data={run.eda.web_histogram} margin={margin}>
          <CartesianGrid vertical={false} stroke={grid} />
          <XAxis dataKey="bin" tick={axis} tickLine={false} minTickGap={10} />
          <YAxis tick={axis} tickLine={false} tickFormatter={(v) => count(v)} width={48} />
          <Tooltip contentStyle={tooltip} labelFormatter={(v) => `${v} nghìn VNĐ`} formatter={(v) => [count(Number(v)), "Giao dịch"]} />
          <Bar dataKey="count" fill={blue} radius={[3, 3, 0, 0]} isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </Chart>
    <Chart title="Xu hướng bán hàng theo tháng" unit="Năm 2025 · doanh thu và lợi nhuận gộp, triệu VNĐ" insight={run.support?.insights.monthly}>
      <ResponsiveContainer minWidth={0}>
        <LineChart data={monthly} margin={margin}>
          <CartesianGrid vertical={false} stroke={grid} />
          <XAxis dataKey="month" tick={axis} tickLine={false} />
          <YAxis tick={axis} tickLine={false} tickFormatter={moneyInMillion} width={66} />
          <ReferenceLine x="07" stroke="#93a7c0" strokeDasharray="4 4" label={{ value: "Q3", fontSize: 10, position: "insideTopRight" }} />
          <ReferenceLine x="10" stroke="#93a7c0" strokeDasharray="4 4" label={{ value: "Q4", fontSize: 10, position: "insideTopRight" }} />
          <Tooltip contentStyle={tooltip} labelFormatter={(v) => `Tháng ${v}`} formatter={(v, key) => [`${count(Number(v))} VNĐ`, key]} />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Line name="Doanh thu" dataKey="revenue" stroke={blue} strokeWidth={2.5} dot={{ r: 2 }} isAnimationActive={false} />
          <Line name="Lợi nhuận gộp" dataKey="profit" stroke={green} strokeWidth={2.5} dot={{ r: 2 }} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </Chart>
    <Chart title="Hạn sử dụng và mức giảm giá" unit="Tổng hợp trên các cặp hợp lệ · giảm giá (%) theo số ngày còn hạn" insight={run.support?.insights.shelf}>
      <ResponsiveContainer minWidth={0}>
        <LineChart data={shelf} margin={margin}>
          <CartesianGrid vertical={false} stroke={grid} />
          <XAxis dataKey="days" tick={axis} tickLine={false} minTickGap={18} />
          <YAxis tick={axis} tickLine={false} tickFormatter={(v) => `${v}%`} width={47} />
          <Tooltip contentStyle={tooltip} labelFormatter={(days, payload) => {
            const n = payload[0]?.payload.observations;
            return `${days} ngày còn hạn${n === undefined ? "" : ` · ${count(n)} giao dịch`}`;
          }} formatter={(v, key) => [`${amount(Number(v))}%`, key]} />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Line name="Trung vị" dataKey="median" stroke={blue} strokeWidth={2.5} dot={{ r: 2 }} isAnimationActive={false} />
          <Line name="Bình quân" dataKey="mean" stroke={green} strokeWidth={2} strokeDasharray="4 3" dot={false} isAnimationActive={false} />
        </LineChart>
      </ResponsiveContainer>
    </Chart>
    <Chart title="So sánh nhóm hàng" unit="Năm 2025 · doanh thu và lợi nhuận gộp, triệu VNĐ" insight={run.support?.insights.groups}>
      <ResponsiveContainer minWidth={0}>
        <BarChart data={categorySales} margin={margin}>
          <CartesianGrid vertical={false} stroke={grid} />
          <XAxis dataKey="name" tick={axis} tickLine={false} />
          <YAxis tick={axis} tickLine={false} tickFormatter={moneyInMillion} width={66} />
          <Tooltip contentStyle={tooltip} formatter={(v, key) => [`${count(Number(v))} VNĐ`, key]} />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Bar name="Doanh thu" dataKey="revenue" fill={blue} radius={[3, 3, 0, 0]} isAnimationActive={false} />
          <Bar name="Lợi nhuận gộp" dataKey="profit" fill={green} radius={[3, 3, 0, 0]} isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </Chart>
  </div>;
}

export function ProfitChart({ rows, categoryMode, insight }: { rows: CsvRow[]; categoryMode?: boolean; insight?: Insight }) {
  const selected = categoryMode ? rows : [
    ...rows.filter((row) => +row.Delta_GP > 0).slice(0, 3),
    ...rows.filter((row) => +row.Delta_GP < 0).slice(-3),
  ];
  const bars = selected.map((row) => ({
    name: categoryMode ? category[row.category] ?? row.category : row.store_id,
    detail: categoryMode ? category[row.category] ?? row.category : row.unit_name,
    value: Number(row.Delta_GP),
  }));
  const lower = Math.min(0, ...bars.map((bar) => bar.value));
  const upper = Math.max(0, ...bars.map((bar) => bar.value));
  return <Chart
    insight={insight}
    title={categoryMode ? "Đóng góp theo nhóm hàng" : "Cửa hàng đóng góp lớn nhất"}
    unit={categoryMode ? "Δ lợi nhuận gộp Q4 − Q3, triệu VNĐ" : "Tối đa 3 cửa hàng tăng và 3 cửa hàng giảm, triệu VNĐ"}
  >
    <ResponsiveContainer minWidth={0}>
      <BarChart data={bars} layout="vertical" margin={{ left: 0, right: 16, top: 8, bottom: 6 }}>
        <CartesianGrid horizontal={false} stroke={grid} />
        <YAxis dataKey="name" type="category" width={64} tick={axis} tickLine={false} />
        <XAxis type="number" domain={[lower, upper === lower ? upper + 1 : upper]}
          tick={axis} tickLine={false} tickFormatter={moneyInMillion} />
        <ReferenceLine x={0} stroke="#8fa1ba" />
        <Tooltip contentStyle={tooltip} labelFormatter={(v, payload) => payload[0]?.payload.detail ?? v}
          formatter={(v) => [`${count(Number(v))} VNĐ`, "Δ lợi nhuận gộp"]} />
        <Bar dataKey="value" barSize={19} isAnimationActive={false}>
          {bars.map((bar) => <Cell key={bar.name} fill={bar.value < 0 ? red : green} />)}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  </Chart>;
}
