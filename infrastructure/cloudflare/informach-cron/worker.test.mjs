import assert from "node:assert/strict";
import { test } from "node:test";
import { executar, passada } from "./src/index.mjs";
import { APPS_DO_CRON, nomeDoSegredo, rotinasDaPassada } from "./src/plano.mjs";

const segredos = Object.fromEntries(APPS_DO_CRON.map((app) => [nomeDoSegredo(app), `s-${app}`]));

test("toda hora só o urgente; de seis em seis às 04, 10, 16 e 22 UTC; diárias às 04; semanais na segunda e na terça", () => {
  const segunda09 = rotinasDaPassada(new Date("2026-12-07T09:00:00Z"));
  const segunda10 = rotinasDaPassada(new Date("2026-12-07T10:00:00Z"));
  const segunda04 = rotinasDaPassada(new Date("2026-12-07T04:00:00Z"));
  const segunda11 = rotinasDaPassada(new Date("2026-12-07T11:00:00Z"));
  const terca12 = rotinasDaPassada(new Date("2026-12-08T12:00:00Z"));
  const quarta12 = rotinasDaPassada(new Date("2026-12-09T12:00:00Z"));
  const nomes = (lista) => lista.map((r) => `${r.app}/${r.job}`);
  assert.deepEqual(nomes(segunda09), [
    "agenda-da-turma/agenda-routine",
    "agenda-da-turma/email-retry",
    "dia-de-estrela/alertas",
    "bora-treinar/lembretes",
    "cozya/account-departure",
    "agenda-da-turma/account-departure",
    "missao-saber/account-departure",
    "bora-treinar/account-departure",
    "dia-de-estrela/account-departure",
  ]);
  // A passada comum acorda cinco apps (eram nove): é o que guarda a cota de CPU da Vercel.
  assert.equal(new Set(segunda09.map((r) => r.app)).size, 5);
  assert.equal(segunda10.length, 17);
  assert.ok(nomes(segunda10).includes("admin/admin-watch"));
  assert.ok(nomes(segunda04).includes("conta/account-maintenance"));
  assert.ok(nomes(segunda04).includes("cozya/auth-cleanup"));
  assert.ok(!nomes(segunda10).includes("cozya/auth-cleanup"));
  assert.ok(nomes(segunda11).includes("admin/admin-weekly"));
  assert.ok(nomes(terca12).includes("missao-saber/weekly-report"));
  assert.ok(!nomes(quarta12).includes("missao-saber/weekly-report"));
  // Nenhuma passada passa do teto de pedidos, mesmo com os lotes no máximo.
  for (const lista of [segunda04, segunda11, terca12])
    assert.ok(lista.length + 9 + 9 < 45, "passada cabe no teto de subpedidos");
});

test("chama cada rotina com o segredo da própria app e segue o cursor da Agenda", async () => {
  const pedidos = [];
  globalThis.fetch = async (url, init) => {
    pedidos.push({ url: String(url), auth: init.headers.Authorization });
    const u = new URL(String(url));
    if (u.pathname.endsWith("agenda-routine")) {
      const fim = u.searchParams.get("cursor") === "c2";
      return Response.json({
        hasMore: !fim,
        cursor: fim ? null : u.searchParams.get("cursor") ? "c2" : "c1",
        failed: 0,
      });
    }
    return new Response("{}", { status: 200 });
  };
  const resultados = await passada(new Date("2026-12-09T16:00:00Z"), segredos);
  assert.ok(resultados.every((r) => r.ok));
  const agenda = pedidos.filter((p) => p.url.includes("agenda-routine"));
  assert.deepEqual(
    agenda.map((p) => new URL(p.url).search),
    ["", "?cursor=c1", "?cursor=c2"],
  );
  const conta = pedidos.find((p) => p.url === "https://conta.informach.com.br/api/jobs/billing");
  assert.equal(conta.auth, "Bearer s-conta");
});

test("resumo semanal segue os cabeçalhos e conta 503 como falha sem parar os lotes", async () => {
  let n = 0;
  globalThis.fetch = async () => {
    n += 1;
    const headers = { "x-report-week": "2026-W50", ...(n < 3 ? { "x-next-cursor": `f${n}` } : {}) };
    return new Response(null, { status: n === 2 ? 503 : 200, headers });
  };
  const resultado = await executar(
    segredos,
    { app: "missao-saber", job: "weekly-report", loop: "cursor-header" },
    () => {},
  );
  assert.equal(n, 3);
  assert.equal(resultado.ok, false);
});

test("falta de segredo vira falha da rotina, não queda da passada", async () => {
  globalThis.fetch = async () => new Response("{}", { status: 200 });
  const resultados = await passada(new Date("2026-12-09T16:00:00Z"), { CRON_SECRET_COZYA: "x" });
  assert.ok(resultados.some((r) => r.app === "cozya" && r.ok));
  assert.ok(resultados.some((r) => r.app === "conta" && !r.ok));
});
