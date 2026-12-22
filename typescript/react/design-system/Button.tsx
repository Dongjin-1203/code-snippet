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
  /** 처리 중 표시. 누를 수 없게 하고 aria-busy를 켠다. */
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
      disabled={disabled || loading}
      aria-busy={loading || undefined}
    >
      {loading && <span className={styles.spinner} aria-hidden="true" />}
      {children}
    </button>
  );
}
