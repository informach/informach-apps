import type { GroupInput, SessionInput } from "@/features/sessoes/schema";

/**
 * A fila offline do app web guarda no IndexedDB o treino que o servidor recusou ou que ficou sem
 * rede, e a `FilaOffline` reenvia depois. No aparelho o banco é local: não há rede para esperar, e
 * uma recusa (perfil apagado) não melhora com o tempo. Sem fila, o player mostra o motivo em vez de
 * dizer que guardou um treino que nunca chegaria ao histórico.
 */
export type Envio = SessionInput | GroupInput;
export const ehGrupo = (e: Envio): e is GroupInput => "sessoes" in e;

/**
 * Só o erro inesperado (uma falha do SQLite) passa por aqui: `guardarPendente` recusa, e o player
 * mostra "Tentar salvar novamente" com o treino ainda na tela. As outras recusas mostram o motivo.
 */
export const GUARDAR_NA_FILA: ReadonlySet<string> = new Set(["UNEXPECTED"]);

export async function guardarPendente(_scope: unknown, _payload: Envio, _motivo?: string) {
  throw new Error("O app do celular não tem fila offline.");
}
