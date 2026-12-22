# design-system

Figma "My Front Design" 디자인 시스템을 옮긴 토큰(CSS 변수)과 기본 컴포넌트 5개.
Next.js(App Router) + React + TypeScript + CSS Modules. 추가 라이브러리 없음.

- 의존성: `next>=14`, `react>=18`, `typescript>=5`
- 규칙과 토큰 표: [DESIGN.md](DESIGN.md) — 화면을 만들 때 이 문서를 기준으로 삼는다.

## 파일 구성

| 파일 | 내용 |
|---|---|
| `DESIGN.md` | 토큰 표, 사용 규칙, Figma에 없는 항목 |
| `tokens.css` | 색(Light/Dark)·글자·간격·치수·모서리·그림자 CSS 변수 |
| `Button.tsx` / `.module.css` | 종류 5개 × 크기 3개, 비활성, 로딩 |
| `Input.tsx` / `.module.css` | 라벨·도움말·오류 |
| `Modal.tsx` / `.module.css` | 확인·취소·닫기, Esc, 포커스 가둠·복귀 (`<dialog>`) |
| `Card.tsx` / `.module.css` | 제목·설명·본문·하단 버튼 |
| `Table.tsx` / `.module.css` | 열 정렬, 빈 상태, 로딩 |
| `Examples.tsx` | 5개를 한 화면에 모은 미리보기 페이지 |

## 쓰는 법

폴더를 앱 안(예: `src/design-system/`)에 복사하고 `tokens.css`를 루트 레이아웃에서 한 번 import한다.

```tsx
// app/layout.tsx
import "@/design-system/tokens.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">{/* 다크 모드: className="dark" */}
      <body>{children}</body>
    </html>
  );
}
```

미리보기: `app/page.tsx`에 `export { Examples as default } from "@/design-system/Examples";`

## 컴포넌트 예시

```tsx
// Button: variant = primary | secondary | outline | ghost | destructive, size = sm | md | lg
<Button onClick={save}>저장</Button>
<Button variant="outline" size="sm" disabled>비활성</Button>
<Button loading>저장 중</Button>           {/* 클릭 막힘, aria-disabled·aria-busy, 포커스는 유지 */}
<Button aria-disabled="true">막힘</Button> {/* 호출자 aria-disabled도 같은 방식: 포커스 유지, 클릭·폼 제출·상위 전파 차단 */}

// Input: label은 필수. error가 있으면 helper 대신 오류를 보여주고 aria-invalid를 켠다.
<Input label="이메일" type="email" helper="회사 메일을 입력하세요." />
<Input label="이름" value={name} onChange={(e) => setName(e.target.value)}
       error={name ? undefined : "이름을 입력하세요."} />

// Modal: open 상태는 부모가 가진다. onConfirm이 없으면 확인 버튼을 그리지 않는다.
<Modal open={open} onClose={() => setOpen(false)} title="삭제할까요?"
       description="삭제하면 되돌릴 수 없습니다."
       onConfirm={remove} confirmLabel="삭제" confirmVariant="destructive" />

// Card
<Card title="카드 제목" description="짧은 설명"
      footer={<><Button variant="outline">취소</Button><Button>확인</Button></>}>
  본문
</Card>

// Table: caption은 화면 읽기 프로그램용(화면에는 숨김). key는 행 타입의 키만 허용(오타는 타입 오류). sortable 열은 머리글이 버튼이 된다.
<Table
  caption="항목 목록"
  columns={[
    { key: "name", header: "이름", sortable: true },
    { key: "due", header: "마감일", width: 120, sortable: true },
  ]}
  rows={rows}
  rowKey={(row) => row.id}
  loading={isLoading}
  emptyMessage="항목이 없습니다."
/>
```

## 접근성

- 모든 버튼은 `<button>`이라 Tab·Enter·Space로 조작된다. 포커스는 `--ring`으로 보인다.
- 로딩·`aria-disabled` 버튼은 JavaScript가 붙기 전에는 `disabled`로, 붙은 뒤에는 `aria-disabled`로 그려 제출을 막는다. 서버 액션의 중복 제출은 `useFormStatus` 등으로 따로 막는다.
- Input은 `<label for>`로 연결되고, 도움말·오류는 `aria-describedby`로 읽힌다.
- Modal은 `aria-labelledby`(제목)·`aria-describedby`(설명)를 갖는다. 열면 안으로 포커스가 가고, Tab·Shift+Tab이 모달 안에서만 돌며(브라우저 주소창으로도 빠지지 않음), Esc·닫기·취소·배경 클릭으로 닫히고, 닫으면 연 버튼으로 포커스가 돌아간다.
- Table은 숨긴 `<caption>`과 `<th scope="col">`로 표 이름과 열 머리글을 읽힌다. 정렬 열에 `aria-sort`, 로딩 중에 `aria-busy`와 `role="status"`를 둔다.

## 확인 방법

레포 CI는 Python만 검사한다. 이 폴더는 임시 Next.js 앱(레포 밖)에 복사해 `tsc --noEmit`(strict), `next build`, 브라우저 동작 확인으로 검증했다.
