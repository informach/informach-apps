import { waitUntil } from "@vercel/functions";
import { CONNECT_TIMEOUT_SECONDS } from "./timeouts";

/**
 * Quanto tempo uma conexão parada fica aberta no pool, em segundos, na Vercel.
 * Curto de propósito: a função espera esse tempo acordada depois de cada
 * consulta (ver `keepAliveUntilIdle`).
 */
export const SERVERLESS_IDLE_SECONDS = 5;
/** Folga depois do fechamento das conexões ociosas antes de deixar a função dormir. */
const RELEASE_MARGIN_MS = 1_500;

let pending: { timer: ReturnType<typeof setTimeout>; resolve: () => void } | null = null;

/**
 * Mantém a função acordada até o pool fechar as conexões ociosas.
 *
 * No modo Fluid, a Vercel congela a instância entre requisições e a reaproveita
 * depois. Congelada, o timer de ociosidade do `postgres` não roda, o Neon
 * derruba a conexão do lado dele, e a primeira consulta depois de acordar vai
 * para um socket morto e falha (em 12/2026, horas inteiras de `ops.job_runs`
 * ficaram sem registro assim). É o problema que o `attachDatabasePool` da
 * Vercel resolve, mas ele não reconhece o pool do `postgres`; isto faz o mesmo:
 * a cada consulta, adia o fim da requisição (`waitUntil`) até depois do
 * fechamento das conexões ociosas. Fora de uma requisição da Vercel (testes,
 * scripts, build), `waitUntil` não faz nada.
 */
export function keepAliveUntilIdle(): void {
  if (pending) {
    clearTimeout(pending.timer);
    pending.resolve();
  }
  let resolve!: () => void;
  const promise = new Promise<void>((done) => {
    resolve = done;
  });
  const timer = setTimeout(
    () => {
      pending = null;
      resolve();
    },
    SERVERLESS_IDLE_SECONDS * 1_000 + RELEASE_MARGIN_MS,
  );
  pending = { timer, resolve };
  try {
    waitUntil(promise);
  } catch {
    // Sem contexto de requisição: nada a segurar.
  }
}

/**
 * Opções de pool para a Vercel: conexões ociosas fecham em poucos segundos e a
 * função fica acordada até isso acontecer. Em qualquer outro lugar, nada muda.
 * `debug` é chamado pelo `postgres` antes de cada consulta.
 */
export function serverlessPoolOptions(
  environment: Record<string, string | undefined> = process.env,
) {
  if (!environment.VERCEL) return {};
  return {
    idle_timeout: SERVERLESS_IDLE_SECONDS,
    connect_timeout: CONNECT_TIMEOUT_SECONDS,
    debug: keepAliveUntilIdle,
  };
}
