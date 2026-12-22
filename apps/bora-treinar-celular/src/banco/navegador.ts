import initSqlJs from "sql.js";
import wasmUrl from "sql.js/dist/sql-wasm.wasm?url";
import type { Motor } from "./motor";

const CHAVE = "bora-celular:banco";

/**
 * Só para desenvolver no navegador (`pnpm dev`): o mesmo SQLite em WASM, guardado no
 * localStorage depois de cada gravação. O APK usa o motor nativo.
 */
export async function motorDoNavegador(): Promise<Motor> {
  const SQL = await initSqlJs({ locateFile: () => wasmUrl });
  const salvo = localStorage.getItem(CHAVE);
  const db = salvo
    ? new SQL.Database(Uint8Array.from(atob(salvo), (c) => c.charCodeAt(0)))
    : new SQL.Database();
  let emTransacao = false;
  const guardar = () => {
    if (emTransacao) return;
    const bytes = db.export();
    let texto = "";
    for (let i = 0; i < bytes.length; i += 0x8000)
      texto += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    localStorage.setItem(CHAVE, btoa(texto));
  };
  return {
    async consultar(sql, params) {
      const stmt = db.prepare(sql);
      try {
        stmt.bind(params);
        const linhas: Record<string, unknown>[] = [];
        while (stmt.step()) linhas.push(stmt.getAsObject());
        return linhas;
      } finally {
        stmt.free();
      }
    },
    async executar(sql, params) {
      db.run(sql, params);
      const mudancas = db.getRowsModified();
      guardar();
      return mudancas;
    },
    async script(sql) {
      db.exec(sql);
      guardar();
    },
    async iniciar() {
      db.exec("BEGIN");
      emTransacao = true;
    },
    async confirmar() {
      db.exec("COMMIT");
      emTransacao = false;
      guardar();
    },
    async desfazer() {
      if (!emTransacao) return;
      emTransacao = false;
      db.exec("ROLLBACK");
    },
  };
}
