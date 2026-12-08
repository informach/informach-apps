#!/usr/bin/env node
/**
 * `ignoreCommand` dos projetos da Vercel. Sai com 0 para pular o build e com 1
 * para seguir (é a convenção da Vercel).
 *
 * - Só a `main` publica: as demais branches não geram prévia (o plano Hobby
 *   tem cota de builds, e a prévia exigiria variáveis próprias).
 * - Na `main`, só builda o app que a mudança alcança, pelo grafo do Turborepo
 *   (`turbo-ignore` compara com o último deploy de produção do projeto). Uma
 *   migração nova em `packages/db` alcança todo app que usa o banco, e o
 *   primeiro build da fila aplica a migração.
 */
import { spawnSync } from "node:child_process";

if (process.env.VERCEL_GIT_COMMIT_REF !== "main") {
  console.log(`Pulando: só a main publica (branch ${process.env.VERCEL_GIT_COMMIT_REF}).`);
  process.exit(0);
}
const result = spawnSync("npx", ["--yes", "turbo-ignore@2", "--fallback=HEAD^1"], {
  stdio: "inherit",
  shell: process.platform === "win32",
});
process.exit(result.status ?? 1);
