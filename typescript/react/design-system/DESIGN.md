# 디자인 시스템

화면을 만들 때 이 문서와 `tokens.css`를 기준으로 삼는다.
출처: Figma "My Front Design"의 Foundation·Components·Templates 페이지 (2026-12-22 확인).
Figma에 없는 값은 "Figma에 없음"으로 적었고, 코드에서 쓰는 임시값은 그렇다고 밝혔다.

## 규칙

1. 컴포넌트와 화면은 **Semantic 토큰**(`--background`, `--primary` …)만 쓴다. Primitive(`--color-blue-600` …)와 hex 값을 직접 쓰지 않는다.
2. 간격은 `calc(var(--spacing) * n)`, 컴포넌트 치수는 `--size-*`, 모서리는 `--radius-*`, 그림자는 `--shadow-*`, 글자는 `font: var(--font-*)` + `letter-spacing: var(--tracking-*)`로 쓴다.
3. 다크 모드는 `<html class="dark">`로 바꾼다. Semantic 토큰만 쓰면 컴포넌트를 고칠 필요가 없다.
4. 토큰 이름은 shadcn/ui CSS 변수와 같다. 글자·간격 스케일은 Wanted Montage를 따른다(Figma 표지 설명).
5. 비활성은 요소 전체 `opacity: var(--opacity-disabled)`(0.4)로 표현한다.

## 색 (Semantic)

| 토큰 | Light | Dark | 쓰임 |
|---|---|---|---|
| `--background` / `--foreground` | #ffffff / #0a0a0a | #0a0a0a / #fafafa | 페이지 바탕·기본 글자 |
| `--card` / `--card-foreground` | #ffffff / #0a0a0a | #171717 / #fafafa | 카드·표 패널 |
| `--popover` / `--popover-foreground` | #ffffff / #0a0a0a | #171717 / #fafafa | 모달·떠 있는 면 |
| `--primary` / `--primary-foreground` | #2563eb / #ffffff | #3b82f6 / #ffffff | 주요 동작 |
| `--primary-subtle` / `--primary-muted` | #dbeafe / #60a5fa | #172554 / #1e40af | 강조 배경·보조 강조 |
| `--secondary` / `--secondary-foreground` | #f5f5f5 / #171717 | #262626 / #fafafa | 보조 버튼 |
| `--muted` / `--muted-foreground` | #f5f5f5 / #737373 | #262626 / #a3a3a3 | 약한 면·보조 글자·placeholder |
| `--accent` / `--accent-foreground` | #f5f5f5 / #171717 | #262626 / #fafafa | 선택·강조 면 |
| `--destructive` / `--destructive-foreground` | #dc2626 / #ffffff | #ef4444 / #ffffff | 삭제·오류 |
| `--border` | #e5e5e5 | #262626 | 구분선·카드 테두리 |
| `--input` | #e5e5e5 | #404040 | 입력창 테두리 |
| `--ring` | #3b82f6 | #60a5fa | 포커스 표시 |
| `--status-positive` / `-subtle` | #16a34a / #f0fdf4 | #22c55e / #052e16 | 성공·진행 |
| `--status-cautionary` / `-subtle` | #d97706 / #fffbeb | #fbbf24 / #451a03 | 주의·검토 |
| `--status-negative` / `-subtle` | #dc2626 / #fef2f2 | #ef4444 / #450a0a | 실패·지연 |

Primitive: neutral·blue·red·green·amber 각 50~950 (Tailwind 팔레트와 같은 값). 전체 값은 `tokens.css`.

## 글자

글꼴: Inter. **한글 글꼴은 Figma에 없음** → 시스템 글꼴로 대체된다. 자간은 Figma의 %를 em으로 옮겼다(예: 1.45% → 0.0145em).

| 토큰 | 굵기 | 크기/줄높이 | 자간 | 쓰임 |
|---|---|---|---|---|
| display-1 / 2 / 3 | 700 | 56/72 · 40/52 · 36/48 | -3.19% · -2.82% · -2.7% | 큰 표제 |
| title-1 / 2 / 3 | 700 | 32/44 · 28/38 · 24/32 | -2.53% · -2.36% · -2.3% | 페이지 제목 |
| heading-1 / 2 | 600 | 22/30 · 20/28 | -1.94% · -1.2% | 구역 제목 |
| headline-1 / 2 | 600 | 18/26 · 17/24 | -0.2% · 0 | 카드·모달 제목 |
| body-1 (reading) | 400 | 16/24 (26) | 0.57% | 본문, lg 버튼 |
| body-2 (reading) | 400 | 15/22 (24) | 0.96% | 입력값·표 셀·설명 |
| label-1 (reading) | 500 | 14/20 (22) | 1.45% | 라벨, md 버튼 |
| label-2 | 500 | 13/18 | 1.94% | 표 머리글, sm 버튼 |
| caption-1 / 2 | 400 | 12/16 · 11/14 | 2.52% · 3.11% | 도움말·오류 |

## 간격·모서리·그림자

- 간격: `--spacing` = 4px. 쓰는 배수 0.5, 1, 1.5, 2, 3, 4, 5, 6, 8, 10, 12, 16 (2~64px).
- 모서리: none 0 · xs 4 · sm 6 · md 8 · lg 12 · xl 16 · full 9999.
- 그림자(Elevation): xs · sm · md · lg · xl · spread. 카드·표 패널 = sm, 모달 = lg.
- 치수: control sm 32 · md 40 · lg 48(버튼 높이, Input 필드 40), Input 폭 320, Card 폭 360.
- 레이아웃 그리드·브레이크포인트: Figma에 없음.

## 컴포넌트 기준

| 컴포넌트 | 크기·모양 | 토큰 | Figma |
|---|---|---|---|
| Button | sm 32h·px12·sm 모서리·label-2 / md 40h·px16·md·label-1 / lg 48h·px20·md·body-1 | primary · secondary · outline(background+border) · ghost · destructive | 있음 (로딩·포커스·hover는 없음) |
| Input | 라벨-필드-도움말 세로 간격 6, 필드 40h·px12·md 모서리 | `--input` 테두리, Focus `--ring` 2px, Error `--destructive` | 있음 |
| Card | p24·간격16·lg 모서리·border·shadow-sm, 하단 버튼 오른쪽 정렬 간격8 | `--card` | 있음 |
| Modal | Card와 같은 간격·글자, 폭 `--size-modal-width` | `--popover`, shadow-lg | **Figma에 없음** |
| Table | 머리글 py8·px12 label-2 muted / 행 p12 body-2, 첫 열 label-1, 행 아래 border | `--card`, `--border` | 템플릿 "Table panel"만 있음 (정렬·빈·로딩 상태 없음) |

## Figma에 없음 (구현 임시값)

| 항목 | 구현에서 쓴 값 |
|---|---|
| 모달 컴포넌트 | Card 구조 + `--popover` + `--shadow-lg` |
| 모달 폭 `--size-modal-width` | 400px (Card 360보다 한 단계 넓게) |
| 배경막 `--overlay` | rgb(10 10 10 / 0.5) = neutral-950의 50% |
| 버튼·닫기 버튼 포커스 표시 `--focus-ring-width`·`--focus-ring-offset` | `--ring` 2px outline, 간격 2px (Input Focus 테두리 2px를 따름) |
| hover·pressed 상태 | 구현하지 않음 |
| 버튼 로딩 표시 `--spinner-stroke`·`--duration-spin`·`--duration-spin-reduced` | 글자색 원형 회전, 선 2px, 1바퀴 800ms(움직임 줄이기 설정이면 2400ms) + `aria-busy` |
| 표 정렬 표시·빈 상태·로딩 상태 | 머리글 옆 ▲▼↕, 가운데 정렬 `--muted-foreground` 글자 |
| 한글 글꼴, 그리드·브레이크포인트 | 정하지 않음 (한글은 시스템 글꼴로 대체) |
