import { DatabaseSync } from "node:sqlite";
import type { Motor } from "./motor";

/** Banco em memória dos testes, pelo SQLite que vem no Node. */
export function motorEmMemoria(): Motor {
  const db = new DatabaseSync(":memory:");
  return {
    async consultar(sql, params) {
      return db.prepare(sql).all(...params) as Record<string, unknown>[];
    },
    async executar(sql, params) {
      return Number(db.prepare(sql).run(...params).changes);
    },
    async script(sql) {
      db.exec(sql);
    },
    async iniciar() {
      db.exec("BEGIN");
    },
    async confirmar() {
      db.exec("COMMIT");
    },
    async desfazer() {
      if (db.isTransaction) db.exec("ROLLBACK");
    },
  };
}
