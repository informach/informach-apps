import { useMemo } from "react";
import { useLocation, useNavigate, useSearchParams as useParams } from "react-router";
import { avisarMudanca } from "~/banco/banco";

/**
 * O `next/navigation` em cima do react-router, para as telas do app web funcionarem sem mudança.
 * `refresh` recarrega os dados das telas abertas, como o refresh do servidor fazia.
 */
export function useRouter() {
  const navigate = useNavigate();
  return useMemo(
    () => ({
      push: (href: string) => void navigate(href),
      replace: (href: string) => void navigate(href, { replace: true }),
      back: () => void navigate(-1),
      forward: () => void navigate(1),
      refresh: () => avisarMudanca(),
      prefetch: (_href: string) => undefined,
    }),
    [navigate],
  );
}

export function usePathname() {
  return useLocation().pathname;
}

export function useSearchParams() {
  return useParams()[0];
}

export class Redirecionar extends Error {
  constructor(public readonly destino: string) {
    super(`Redirecionar para ${destino}`);
  }
}
export class NaoEncontrado extends Error {}

export function redirect(destino: string): never {
  throw new Redirecionar(destino);
}
export function notFound(): never {
  throw new NaoEncontrado("Não encontrado");
}
export function unstable_rethrow(_erro: unknown) {}
