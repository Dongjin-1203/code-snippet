/**
 * 용도: 종류·크기·비활성·로딩 상태를 가진 버튼.
 * 의존성: react>=18, tokens.css, Button.module.css
 * 사용 예:
 *     <Button variant="primary" size="md" onClick={save}>저장</Button>
 *     <Button variant="outline" loading>불러오는 중</Button>
 * 출처: Figma "My Front Design" Components › Button (Variant × Size × State)
 *       (로딩 상태는 Figma에 없음)
 */
import type { ButtonHTMLAttributes } from "react";

import styles from "./Button.module.css";

export type ButtonVariant =
  | "primary"
  | "secondary"
  | "outline"
  | "ghost"
  | "destructive";
export type ButtonSize = "sm" | "md" | "lg";

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
  /**
   * 처리 중 표시. 클릭은 막지만 disabled 대신 aria-disabled를 써서
   * 포커스가 버튼에 남는다(모달 안 포커스 유지). aria-busy도 켠다.
   */
  loading?: boolean;
}

export function Button({
  variant = "primary",
  size = "md",
  loading = false,
  disabled,
  type = "button",
  className,
  children,
  onClick,
  ...rest
}: ButtonProps) {
  const classes = [styles.button, styles[variant], styles[size], className]
    .filter(Boolean)
    .join(" ");

  return (
    <button
      {...rest}
      type={type}
      className={classes}
      disabled={disabled}
      aria-disabled={loading || undefined}
      aria-busy={loading || undefined}
      onClick={loading ? (event) => event.preventDefault() : onClick}
    >
      {loading && <span className={styles.spinner} aria-hidden="true" />}
      {children}
    </button>
  );
}
