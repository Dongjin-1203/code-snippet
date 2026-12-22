/**
 * 용도: 열 정렬·빈 상태·로딩 상태를 가진 데이터 표.
 * 의존성: react>=18, tokens.css, Table.module.css
 * 사용 예:
 *     <Table
 *       caption="프로젝트 목록"
 *       columns={[
 *         { key: "name", header: "이름", sortable: true },
 *         { key: "due", header: "마감일", width: 120, sortable: true },
 *       ]}
 *       rows={rows}
 *       rowKey={(row) => row.id}
 *     />
 * 출처: Figma "My Front Design" Templates › Web / Dashboard › Table panel
 *       (정렬·빈 상태·로딩 상태는 Figma에 없음)
 */
"use client";

import { type ReactNode, useMemo, useState } from "react";

import styles from "./Table.module.css";

export interface TableColumn<Row> {
  key: string;
  header: string;
  /** 고정 너비(px). 없으면 남은 너비를 나눠 쓴다. */
  width?: number;
  sortable?: boolean;
  /** 셀 표시. 없으면 row[key]를 문자열로 보여준다. */
  render?: (row: Row) => ReactNode;
  /** 정렬 기준 값. 없으면 row[key]를 쓴다. */
  sortValue?: (row: Row) => string | number;
}

export interface TableProps<Row> {
  columns: TableColumn<Row>[];
  rows: Row[];
  rowKey: (row: Row) => string | number;
  /** 화면 읽기 프로그램용 표 이름. 화면에는 숨긴다. */
  caption: string;
  loading?: boolean;
  emptyMessage?: string;
  loadingMessage?: string;
}

type SortState = { key: string; direction: "asc" | "desc" } | null;

function cellValue<Row>(row: Row, key: string): unknown {
  return (row as Record<string, unknown>)[key];
}

export function Table<Row>({
  columns,
  rows,
  rowKey,
  caption,
  loading = false,
  emptyMessage = "표시할 데이터가 없습니다.",
  loadingMessage = "불러오는 중…",
}: TableProps<Row>) {
  const [sort, setSort] = useState<SortState>(null);

  const sortedRows = useMemo(() => {
    if (!sort) return rows;
    const column = columns.find((c) => c.key === sort.key);
    if (!column) return rows;
    const getValue =
      column.sortValue ?? ((row: Row) => String(cellValue(row, column.key) ?? ""));
    const sign = sort.direction === "asc" ? 1 : -1;
    return [...rows].sort((a, b) => {
      const va = getValue(a);
      const vb = getValue(b);
      if (typeof va === "number" && typeof vb === "number") {
        return (va - vb) * sign;
      }
      return String(va).localeCompare(String(vb), "ko") * sign;
    });
  }, [rows, columns, sort]);

  const toggleSort = (key: string) => {
    setSort((prev) =>
      prev?.key === key && prev.direction === "asc"
        ? { key, direction: "desc" }
        : { key, direction: "asc" },
    );
  };

  return (
    <div className={styles.wrapper}>
      <table className={styles.table} aria-busy={loading || undefined}>
        <caption className={styles.caption}>{caption}</caption>
        <thead>
          <tr>
            {columns.map((column) => {
              const active = sort?.key === column.key;
              const ariaSort = active
                ? sort.direction === "asc"
                  ? "ascending"
                  : "descending"
                : undefined;
              return (
                <th
                  key={column.key}
                  scope="col"
                  className={styles.th}
                  style={column.width ? { width: column.width } : undefined}
                  aria-sort={column.sortable ? (ariaSort ?? "none") : undefined}
                >
                  {column.sortable ? (
                    <button
                      type="button"
                      className={styles.sortButton}
                      onClick={() => toggleSort(column.key)}
                    >
                      {column.header}
                      <span className={styles.sortIcon} aria-hidden="true">
                        {active ? (sort.direction === "asc" ? "▲" : "▼") : "↕"}
                      </span>
                    </button>
                  ) : (
                    column.header
                  )}
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {loading ? (
            <tr>
              <td colSpan={columns.length} className={styles.status} role="status">
                {loadingMessage}
              </td>
            </tr>
          ) : sortedRows.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className={styles.status}>
                {emptyMessage}
              </td>
            </tr>
          ) : (
            sortedRows.map((row) => (
              <tr key={rowKey(row)}>
                {columns.map((column, index) => (
                  <td
                    key={column.key}
                    className={index === 0 ? styles.tdPrimary : styles.td}
                  >
                    {column.render
                      ? column.render(row)
                      : String(cellValue(row, column.key) ?? "")}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
