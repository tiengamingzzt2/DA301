import type { ReactNode } from "react";

export function GridTable({ labels, rows, label, explanatory = false }: { labels: string[]; rows: ReactNode[][]; label: string; explanatory?: boolean }) {
  return <div className="table-scroll" tabIndex={0} aria-label={label}>
    <table aria-label={label} className={explanatory ? "explanatory-table" : undefined}>
      <thead><tr>{labels.map((title) => <th key={title} scope="col">{title}</th>)}</tr></thead>
      <tbody>
        {rows.length ? rows.map((cells, i) => <tr key={i}>{cells.map((cell, j) => (
          j === 0 ? <th key={j} scope="row">{cell}</th> : <td key={j}>{cell}</td>
        ))}</tr>) : <tr><td colSpan={labels.length}>Không có bản ghi trong phiên chạy.</td></tr>}
      </tbody>
    </table>
  </div>;
}

