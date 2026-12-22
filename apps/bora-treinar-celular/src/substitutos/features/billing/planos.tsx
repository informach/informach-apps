import type { ReactNode } from "react";

/**
 * No aparelho tudo é liberado: não há folha de planos. Um cadeado que ainda apareça (limite de
 * perfis) vira só o conteúdo, sem levar a lugar nenhum.
 */
export function usePlanos() {
  return (_motivo?: string) => undefined;
}

export function PlanosProvider({ children }: { children: ReactNode; estado?: unknown }) {
  return <>{children}</>;
}

export function Cadeado({
  className,
  children,
}: {
  motivo?: string;
  className?: string;
  children: ReactNode;
}) {
  return <span className={className}>{children}</span>;
}
