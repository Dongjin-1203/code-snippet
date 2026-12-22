/**
 * 용도: 열 정의와 행 데이터로 그리는 데이터 표. 행이 없으면 빈 상태 문구를 보여준다.
 * 의존성: react>=18, tokens.css, Table.module.css
 * 사용 예:
 *     <Table
 *       caption="항목 목록"
 *       columns={[
 *         { key: "name", header: "이름" },
 *         { key: "due", header: "마감일", width: 120 },
 *       ]}
 *       rows={rows}
 *       rowKey={(row) => row.id}
 *     />
 * 출처: Figma "My Front Design" Templates › Web / Dashboard › Table panel
 *       (빈 상태는 Figma에 없음)
 */
import type { ReactNode } from "react";

import styles from "./Table.module.css";

/** 행 타입의 문자열 키만 열 키로 쓸 수 있다. 오타는 타입 오류가 된다. */
export type TableKey<Row> = Extract<keyof Row, string>;

export interface TableColumn<Row> {
  key: TableKey<Row>;
  header: string;
  /** 고정 너비(px). 없으면 남은 너비를 나눠 쓴다. */
  width?: number;
  /** 셀 표시. 없으면 row[key]를 문자열로 보여준다. */
  render?: (row: Row) => ReactNode;
}

export interface TableProps<Row> {
  columns: TableColumn<Row>[];
  rows: Row[];
  rowKey: (row: Row) => string | number;
  /** 화면 읽기 프로그램용 표 이름. 화면에는 숨긴다. */
  caption: string;
  emptyMessage?: string;
}

export function Table<Row>({
  columns,
  rows,
  rowKey,
  caption,
  emptyMessage = "표시할 데이터가 없습니다.",
}: TableProps<Row>) {
  return (
    <div className={styles.wrapper}>
      <table className={styles.table}>
        <caption className={styles.caption}>{caption}</caption>
        <thead>
          <tr>
            {columns.map((column) => (
              <th
                key={column.key}
                scope="col"
                className={styles.th}
                style={column.width ? { width: column.width } : undefined}
              >
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className={styles.empty}>
                {emptyMessage}
              </td>
            </tr>
          ) : (
            rows.map((row) => (
              <tr key={rowKey(row)}>
                {columns.map((column, index) => (
                  <td
                    key={column.key}
                    className={index === 0 ? styles.tdPrimary : styles.td}
                  >
                    {column.render
                      ? column.render(row)
                      : String(row[column.key] ?? "")}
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
