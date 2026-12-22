import { MIGRACOES } from "./esquema";
import type { Motor, Valor } from "./motor";

/**
 * Marca de "estou dentro de uma transação". Os repositórios do app web recebem `tx` opcional; aqui
 * ele diz só isso: quem recebe `tx` grava direto, quem não recebe entra na fila de escrita.
 */
export type Tx = { readonly dentroDaTransacao: true };
const TX: Tx = { dentroDaTransacao: true };

let motor: Motor | null = null;
let pronto: Promise<void> | null = null;
/** Uma escrita por vez: o SQLite tem uma conexão só, e uma transação não pode pegar carona em outra. */
let fila: Promise<unknown> = Promise.resolve();
const avisos = new Set<() => void>();

/** Liga o banco ao motor do ambiente e aplica as migrações que faltam. */
export function abrirBanco(m: Motor) {
  motor = m;
  pronto = migrar(m);
  return pronto;
}

async function migrar(m: Motor) {
  await m.script("PRAGMA foreign_keys = ON;");
  // versão própria, numa tabela: o plugin nativo usa o `PRAGMA user_version` para ele
  await m.script("CREATE TABLE IF NOT EXISTS _migracoes (versao INTEGER NOT NULL);");
  const [linha] = await m.consultar("SELECT max(versao) AS versao FROM _migracoes", []);
  const versao = Number(linha?.versao ?? 0);
  for (let i = versao; i < MIGRACOES.length; i++) {
    await m.iniciar();
    try {
      await m.script(MIGRACOES[i] as string);
      await m.executar("INSERT INTO _migracoes (versao) VALUES (?)", [i + 1]);
      await m.confirmar();
    } catch (erro) {
      await m.desfazer();
      throw erro;
    }
  }
  await m.executar("INSERT OR IGNORE INTO families (id, created_at) VALUES (1, ?)", [Date.now()]);
}

async function pegar(): Promise<Motor> {
  if (!motor || !pronto) throw new Error("O banco do aparelho ainda não foi aberto.");
  await pronto;
  return motor;
}

const normalizar = (params: unknown[]): Valor[] =>
  params.map((p) =>
    p === undefined
      ? null
      : typeof p === "boolean"
        ? p
          ? 1
          : 0
        : p instanceof Date
          ? p.getTime()
          : (p as Valor),
  );

export async function consultar<T = Record<string, unknown>>(
  sql: string,
  params: unknown[] = [],
): Promise<T[]> {
  return (await (await pegar()).consultar(sql, normalizar(params))) as T[];
}

export async function primeiro<T = Record<string, unknown>>(
  sql: string,
  params: unknown[] = [],
): Promise<T | null> {
  return (await consultar<T>(sql, params))[0] ?? null;
}

/** Grava. Com `tx`, faz parte da transação aberta; sem, espera a vez na fila de escrita. */
export async function executar(sql: string, params: unknown[] = [], tx?: Tx): Promise<number> {
  const m = await pegar();
  if (tx) return m.executar(sql, normalizar(params));
  return naFila(() => m.executar(sql, normalizar(params)));
}

function naFila<T>(tarefa: () => Promise<T>): Promise<T> {
  const vez = fila.then(tarefa, tarefa);
  fila = vez.catch(() => undefined);
  return vez;
}

/** Tudo ou nada. Quem está dentro grava com o `tx` recebido. */
export async function transacao<T>(operacao: (tx: Tx) => Promise<T>): Promise<T> {
  const m = await pegar();
  const resultado = await naFila(async () => {
    await m.iniciar();
    try {
      const r = await operacao(TX);
      await m.confirmar();
      return r;
    } catch (erro) {
      await m.desfazer();
      throw erro;
    }
  });
  return resultado;
}

/** Quem mostra dados do banco escuta aqui para recarregar depois de uma gravação. */
export function aoMudar(ouvinte: () => void) {
  avisos.add(ouvinte);
  return () => avisos.delete(ouvinte);
}
export function avisarMudanca() {
  for (const ouvinte of avisos) ouvinte();
}

export const comoBooleano = (v: unknown) => v === 1 || v === true || v === "1";
