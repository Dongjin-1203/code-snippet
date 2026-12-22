/**
 * 용도: 제목·설명·본문·하단 버튼 영역을 가진 카드.
 * 의존성: react>=18, tokens.css, Card.module.css
 * 사용 예:
 *     <Card title="카드 제목" description="짧은 설명" footer={<Button>확인</Button>}>
 *       본문
 *     </Card>
 * 출처: Figma "My Front Design" Components › Card
 */
import type { HTMLAttributes, ReactNode } from "react";

import styles from "./Card.module.css";

export interface CardProps extends Omit<HTMLAttributes<HTMLElement>, "title"> {
  title?: ReactNode;
  description?: ReactNode;
  /** 오른쪽 정렬되는 하단 영역. 보통 버튼을 넣는다. */
  footer?: ReactNode;
  /** 제목 태그 수준. 페이지 제목 구조에 맞춘다. */
  headingLevel?: 2 | 3 | 4;
}

export function Card({
  title,
  description,
  footer,
  headingLevel = 3,
  className,
  children,
  ...rest
}: CardProps) {
  const Heading = `h${headingLevel}` as const;

  return (
    <section {...rest} className={[styles.card, className].filter(Boolean).join(" ")}>
      {(title || description) && (
        <header className={styles.header}>
          {title && <Heading className={styles.title}>{title}</Heading>}
          {description && <p className={styles.description}>{description}</p>}
        </header>
      )}
      {children && <div className={styles.body}>{children}</div>}
      {footer && <footer className={styles.footer}>{footer}</footer>}
    </section>
  );
}
