/**
 * 용도: 컴포넌트 5개 사용 예시를 한 화면에 모은 미리보기 페이지.
 * 의존성: react>=18, next>=14 (app router), 같은 폴더의 컴포넌트와 tokens.css
 * 사용 예:
 *     // app/page.tsx
 *     export { Examples as default } from "@/design-system/Examples";
 * 출처: -
 */
"use client";

import { useState } from "react";

import { Button } from "./Button";
import { Card } from "./Card";
import { Input } from "./Input";
import { Modal } from "./Modal";
import { Table, type TableColumn } from "./Table";

type Item = { id: number; name: string; owner: string; status: string; due: string };

// 합성 데이터. 실제 데이터를 넣지 않는다.
const ITEMS: Item[] = [
  { id: 1, name: "항목 A", owner: "담당자 1", status: "진행 중", due: "2026-01-15" },
  { id: 2, name: "항목 B", owner: "담당자 2", status: "검토 중", due: "2026-01-28" },
  { id: 3, name: "항목 C", owner: "담당자 3", status: "지연", due: "2026-01-02" },
];

const COLUMNS: TableColumn<Item>[] = [
  { key: "name", header: "이름", sortable: true },
  { key: "owner", header: "담당자", width: 200 },
  { key: "status", header: "상태", width: 120 },
  { key: "due", header: "마감일", width: 120, sortable: true },
];

const VARIANTS = ["primary", "secondary", "outline", "ghost", "destructive"] as const;
const SIZES = ["sm", "md", "lg"] as const;

export function Examples() {
  const [open, setOpen] = useState(false);
  const [saving, setSaving] = useState(false);
  const [name, setName] = useState("");
  const [tableState, setTableState] = useState<"data" | "empty" | "loading">("data");

  return (
    <main style={{ display: "grid", gap: 48, padding: 48, maxWidth: 1200 }}>
      <section id="buttons" aria-labelledby="buttons-title">
        <h2 id="buttons-title">Button</h2>
        <div style={{ display: "grid", gap: 16 }}>
          {VARIANTS.map((variant) => (
            <div key={variant} style={{ display: "flex", gap: 16, alignItems: "center" }}>
              {SIZES.map((size) => (
                <Button key={size} variant={variant} size={size}>
                  Button
                </Button>
              ))}
              <Button variant={variant} disabled>
                Disabled
              </Button>
              <Button variant={variant} loading>
                Loading
              </Button>
            </div>
          ))}
        </div>
      </section>

      <section id="inputs" aria-labelledby="inputs-title">
        <h2 id="inputs-title">Input</h2>
        <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
          <Input label="Label" placeholder="Placeholder" helper="도움말 텍스트" />
          <Input
            label="이름"
            placeholder="이름을 입력하세요"
            value={name}
            onChange={(e) => setName(e.target.value)}
            error={name ? undefined : "이름을 입력하세요."}
          />
          <Input label="Label" placeholder="Placeholder" helper="도움말 텍스트" disabled />
        </div>
      </section>

      <section id="card" aria-labelledby="card-title">
        <h2 id="card-title">Card</h2>
        <Card
          style={{ width: "var(--size-card-width)" }}
          title="카드 제목"
          description="카드에 대한 짧은 설명이 들어갑니다."
          footer={
            <>
              <Button variant="outline">취소</Button>
              <Button>확인</Button>
            </>
          }
        >
          본문 영역입니다. 필요한 콘텐츠나 컴포넌트를 이 슬롯에 넣어 사용하세요.
        </Card>
      </section>

      <section id="modal" aria-labelledby="modal-title">
        <h2 id="modal-title">Modal</h2>
        <Button onClick={() => setOpen(true)}>모달 열기</Button>
        <Modal
          open={open}
          onClose={() => setOpen(false)}
          title="변경 사항을 저장할까요?"
          description="저장하지 않으면 입력한 내용이 사라집니다."
          // 저장 처리를 흉내 낸다: 1.5초 로딩 후 닫기
          onConfirm={() => {
            setSaving(true);
            setTimeout(() => {
              setSaving(false);
              setOpen(false);
            }, 1500);
          }}
          confirmLoading={saving}
          confirmLabel="저장"
        />
      </section>

      <section id="table" aria-labelledby="table-title">
        <h2 id="table-title">Table</h2>
        <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
          <Button size="sm" variant="outline" onClick={() => setTableState("data")}>
            데이터
          </Button>
          <Button size="sm" variant="outline" onClick={() => setTableState("empty")}>
            빈 상태
          </Button>
          <Button size="sm" variant="outline" onClick={() => setTableState("loading")}>
            로딩
          </Button>
        </div>
        <Card title="목록">
          <Table
            caption="항목 목록"
            columns={COLUMNS}
            rows={tableState === "empty" ? [] : ITEMS}
            loading={tableState === "loading"}
            rowKey={(row) => row.id}
          />
        </Card>
      </section>
    </main>
  );
}
