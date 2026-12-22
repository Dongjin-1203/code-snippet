/**
 * 용도: 종류·크기·비활성 상태를 가진 버튼.
 * 의존성: react>=18, tokens.css, Button.module.css
 * 사용 예:
 *     <Button variant="primary" size="md" onClick={save}>저장</Button>
 *     <Button variant="outline" disabled>비활성</Button>
 * 출처: Figma "My Front Design" Components › Button (Variant × Size × State)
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
}

export function Button({
  variant = "primary",
  size = "md",
  type = "button",
  className,
  ...rest
}: ButtonProps) {
  const classes = [styles.button, styles[variant], styles[size], className]
    .filter(Boolean)
    .join(" ");

  return <button {...rest} type={type} className={classes} />;
}
