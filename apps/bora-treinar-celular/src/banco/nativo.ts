import {
  CapacitorSQLite,
  SQLiteConnection,
  type SQLiteDBConnection,
} from "@capacitor-community/sqlite";
import type { Motor } from "./motor";

/** O SQLite do Android, pelo plugin do Capacitor. O arquivo fica nos dados do app. */
export async function motorNativo(): Promise<Motor> {
  const sqlite = new SQLiteConnection(CapacitorSQLite);
  const nome = "bora";
  const existe = (await sqlite.isConnection(nome, false)).result;
  const db: SQLiteDBConnection = existe
    ? await sqlite.retrieveConnection(nome, false)
    : await sqlite.createConnection(nome, false, "no-encryption", 1, false);
  await db.open();
  return {
    async consultar(sql, params) {
      const r = await db.query(sql, params);
      return (r.values ?? []) as Record<string, unknown>[];
    },
    async executar(sql, params) {
      const r = await db.run(sql, params, false);
      return r.changes?.changes ?? 0;
    },
    async script(sql) {
      await db.execute(sql, false);
    },
    async iniciar() {
      await db.beginTransaction();
    },
    async confirmar() {
      await db.commitTransaction();
    },
    async desfazer() {
      if ((await db.isTransactionActive()).result) await db.rollbackTransaction();
    },
  };
}
