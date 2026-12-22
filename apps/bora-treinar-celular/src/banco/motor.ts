/**
 * O SQLite por trás do app, com três motores possíveis: o plugin nativo no Android, o sql.js no
 * navegador (só para desenvolver) e o `node:sqlite` nos testes. Todos falam por esta interface.
 */
export type Valor = string | number | null;

export interface Motor {
  consultar(sql: string, params: Valor[]): Promise<Record<string, unknown>[]>;
  executar(sql: string, params: Valor[]): Promise<number>;
  /** Vários comandos de uma vez, sem parâmetros (esquema). */
  script(sql: string): Promise<void>;
  iniciar(): Promise<void>;
  confirmar(): Promise<void>;
  desfazer(): Promise<void>;
}
