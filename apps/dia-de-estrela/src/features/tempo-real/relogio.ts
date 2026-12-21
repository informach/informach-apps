/**
 * Quando a tela deve se atualizar sozinha. Com o tempo real (SSE) de pé, os
 * avisos chegam por ele e o relógio só cobre o que muda com a hora (virada do
 * dia, adiamento que vence, a próxima tarefa); sem ele, o relógio é o caminho.
 */
export type Relogio = {
  /** Sem conexão de tempo real. */
  intervaloMs: number;
  /** Com a conexão de tempo real de pé. */
  intervaloConectadoMs: number;
};

/** Menor espera entre duas conferências, para nunca virar um laço apertado. */
export const ESPERA_MINIMA_MS = 1000;

/**
 * Quanto esperar até conferir de novo, medido da última atualização (por
 * relógio ou por aviso). Nunca passa de `intervaloMs`, para notar logo que a
 * conexão caiu; com a aba escondida, só confere de novo nesse intervalo, e a
 * volta da aba já atualiza a tela.
 */
export function proximaEspera(
  relogio: Relogio,
  estado: { ultima: number; agora: number; conectado: boolean; visivel: boolean },
): number {
  if (!estado.visivel) return relogio.intervaloMs;
  const limite = estado.conectado ? relogio.intervaloConectadoMs : relogio.intervaloMs;
  const falta = estado.ultima + limite - estado.agora;
  return Math.min(Math.max(falta, ESPERA_MINIMA_MS), relogio.intervaloMs);
}

/** Já passou do prazo da atualização? */
export function deveAtualizar(
  relogio: Relogio,
  estado: { ultima: number; agora: number; conectado: boolean; visivel: boolean },
): boolean {
  if (!estado.visivel) return false;
  const limite = estado.conectado ? relogio.intervaloConectadoMs : relogio.intervaloMs;
  return estado.agora - estado.ultima >= limite;
}
