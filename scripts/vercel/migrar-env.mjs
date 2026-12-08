#!/usr/bin/env node
/**
 * Copia as variáveis de cada serviço do Railway para o projeto equivalente na
 * Vercel (ambiente de produção), sem imprimir nenhum valor. Usado uma vez, na
 * mudança de dezembro de 2026; fica no repositório como registro do que foi
 * levado e do que ficou para trás.
 *
 * Exige o CLI do Railway logado no projeto `informach-apps` e o da Vercel
 * logado na equipe. Uso:
 *
 *   node scripts/vercel/migrar-env.mjs [--apply] [app...]
 *
 * Sem `--apply`, só lista os nomes que iriam e os que ficam.
 *
 * Não vão: o que a plataforma ou as integrações já dão (banco do Neon, Redis do
 * Upstash, `NODE_ENV`), o que só servia ao Railway (`RAILWAY_*`, `RAILPACK_*`,
 * porta, endereço) e qualquer valor que aponte para a rede privada do Railway.
 * `--extra NOME=arquivo` não existe de propósito: valores novos entram pelo
 * painel ou por `vercel env add`, nunca pela linha de comando.
 */
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const SERVICES = {
  admin: "@informach/admin",
  "agenda-da-turma": "@informach/agenda-da-turma",
  cozya: "@informach/cozya",
  "missao-saber": "@informach/missao-saber",
  "bora-treinar": "@informach/bora-treinar",
  "dia-de-estrela": "@informach/dia-de-estrela",
  conta: "@informach/conta",
  edi: "@informach/edi",
  recreio: "@informach/recreio-app",
  "informach-site": "@informach/informach-site",
};

const DROP = new Set([
  "DATABASE_URL",
  "DATABASE_PUBLIC_URL",
  "READONLY_DATABASE_URL",
  "REDIS_URL",
  "NODE_ENV",
  "NPM_CONFIG_PRODUCTION",
  "PORT",
  "HOSTNAME",
]);
const DROP_PREFIX = ["RAILWAY_", "RAILPACK_", "RECREIO_BACKUP_", "RECREIO_OBJECTS_BUCKET"];

/**
 * Valores que mudam na Vercel, todos não secretos:
 * - o monitor de backup do Recreio conferia o projeto do Railway, e o serviço
 *   de backup dele saiu junto (a cópia diária do banco inteiro vai para o R2);
 * - o servidor do Morada ficou desligado, então o Bastidores para de sondar o
 *   Recreio e o Morada, em vez de acusar queda.
 */
const OVERRIDES = {
  recreio: { RECREIO_BACKUP_MONITOR_MODE: "off" },
  admin: { ADMIN_RECREIO_ENABLED: "0" },
};

const apply = process.argv.includes("--apply");
const only = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
const apps = only.length ? only : Object.keys(SERVICES);

function capture(command, args) {
  // No Windows os CLIs são .cmd/.exe resolvidos pelo shell; os argumentos são fixos.
  const result = spawnSync(command, args, {
    encoding: "utf8",
    shell: process.platform === "win32",
    env: { ...process.env, MSYS_NO_PATHCONV: "1" },
    maxBuffer: 16 * 1024 * 1024,
  });
  if (result.status !== 0)
    throw new Error(
      `${command} ${args[0]} falhou (${result.status}): ${result.stderr.slice(0, 300)}`,
    );
  return result.stdout;
}

for (const app of apps) {
  const service = SERVICES[app];
  if (!service) throw new Error(`app desconhecido: ${app}`);
  const variables = JSON.parse(
    capture("railway", [
      "variables",
      "--service",
      service,
      "--environment",
      "production",
      "--json",
    ]),
  );
  const keep = [];
  const dropped = [];
  for (const [key, value] of Object.entries(variables)) {
    const railwayOnly =
      DROP.has(key) ||
      DROP_PREFIX.some((prefix) => key.startsWith(prefix)) ||
      /railway\.internal|up\.railway\.app/.test(String(value));
    if (railwayOnly || value === "") dropped.push(key);
    else keep.push({ key, value: String(value) });
  }
  for (const [key, value] of Object.entries(OVERRIDES[app] ?? {})) {
    const current = keep.find((item) => item.key === key);
    if (current) current.value = value;
    else keep.push({ key, value });
  }
  console.log(`\n${app}: ${keep.length} vão, ${dropped.length} ficam`);
  console.log(`  vão:   ${keep.map((item) => item.key).join(" ")}`);
  console.log(`  ficam: ${dropped.sort().join(" ")}`);
  if (!apply || !keep.length) continue;
  // Uma variável por pedido, com o corpo num arquivo temporário apagado logo
  // depois: o `vercel api` recusa lista e, pela entrada padrão, recebe o JSON
  // truncado no Windows.
  const folder = mkdtempSync(join(tmpdir(), "migrar-env-"));
  const file = join(folder, "body.json");
  const failed = [];
  try {
    for (const { key, value } of keep) {
      writeFileSync(
        file,
        JSON.stringify({ key, value, type: "encrypted", target: ["production"] }),
        { mode: 0o600 },
      );
      try {
        capture("vercel", [
          "api",
          `/v10/projects/${app}/env?upsert=true`,
          "-X",
          "POST",
          "--input",
          file,
          "--raw",
        ]);
      } catch {
        failed.push(key);
      }
    }
  } finally {
    rmSync(folder, { recursive: true, force: true });
  }
  console.log(
    `  gravadas: ${keep.length - failed.length}${failed.length ? `, falharam: ${failed.join(" ")}` : ""}`,
  );
}
