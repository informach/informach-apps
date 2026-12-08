#!/usr/bin/env node
/**
 * Build de um app na Vercel. Roda dentro de `apps/<app>` (Root Directory do
 * projeto), pelo `buildCommand` do `vercel.json` do app.
 *
 * Em produção, aplica as migrações antes de compilar: era o papel do migrator
 * do Railway, e o portão `/api/ready` garantia que o app novo não recebesse
 * tráfego com o banco atrás. Na Vercel o deploy só entra no ar depois que o
 * build termina, então migrar aqui dá a mesma ordem. No plano Hobby os builds
 * da equipe rodam um de cada vez, e uma migração que já está aplicada é no-op.
 *
 * A migração vai pela URL direta do Neon (`DATABASE_URL_UNPOOLED`): DDL e o
 * histórico do Drizzle não combinam com o pooler em modo transação.
 *
 * O Edi confere o cliente OAuth do desktop depois da migração, como o
 * `preDeployCommand` do Railway fazia; a conferência falha diante de drift.
 */
import { spawnSync } from "node:child_process";

const app = process.argv[2];
if (!app) throw new Error("uso: node scripts/vercel/build.mjs <app>");

function run(command, args, env = {}) {
  const result = spawnSync(command, args, {
    stdio: "inherit",
    shell: process.platform === "win32",
    env: { ...process.env, ...env },
  });
  if (result.status !== 0) process.exit(result.status ?? 1);
}

// O site institucional não tem banco.
const usesDatabase = app !== "informach-site";
const production = process.env.VERCEL_ENV === "production";
if (production && usesDatabase) {
  const direct = process.env.DATABASE_URL_UNPOOLED;
  if (!direct) throw new Error("DATABASE_URL_UNPOOLED é obrigatória no build de produção");
  const migration = { DATABASE_URL: direct, INFORMACH_PRODUCTION_DATABASE: "1" };
  run("pnpm", ["--filter", "@informach/db", "db:migrate"], migration);
  if (app === "edi") run("pnpm", ["--filter", "@informach/edi", "setup:oauth"], migration);
}

// O build de cada app (o do Bora baixa antes o detector de pose). `next build`
// direto para Conta e Edi: o resto do script deles monta a pasta standalone,
// que só servia ao Railway.
if (app === "conta" || app === "edi") run("pnpm", ["exec", "next", "build"]);
else run("pnpm", ["run", "build"]);
