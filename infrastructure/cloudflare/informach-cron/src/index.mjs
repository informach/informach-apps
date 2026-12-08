/**
 * Crons dos apps do Informach na Vercel (o plano Hobby só agenda uma vez por
 * dia). Uma passada por hora faz `POST /api/jobs/<job>` em cada app com
 * `Authorization: Bearer <CRON_SECRET da app>`, igual aos serviços de cron do
 * Railway, então as rotas não mudaram. Cada rotina grava a própria execução em
 * `ops.job_runs`, e o Bastidores acusa atraso e falha; aqui só se registra o
 * desfecho no log do Worker e, com `CRON_SENTRY_DSN`, um evento no Sentry.
 *
 * Nunca registrar o cabeçalho de autorização nem o corpo das respostas: as
 * rotas devolvem só contagens, mas o log do Worker não é lugar de conteúdo.
 */
import { nomeDoSegredo, origemDoApp, rotinasDaPassada } from "./plano.mjs";

/** Teto de pedidos por passada (o plano gratuito permite 50 subpedidos). */
const MAX_PEDIDOS = 45;
/** Lotes de uma rotina paginada por passada; o resto fica para a hora seguinte. */
const MAX_LOTES = 10;

function contador() {
  let usados = 0;
  return () => {
    usados += 1;
    if (usados > MAX_PEDIDOS) throw new Error("limite de pedidos da passada");
  };
}

async function chamar(env, rotina, consumir, consulta = "") {
  consumir();
  const segredo = env[nomeDoSegredo(rotina.app)];
  if (!segredo) throw new Error(`sem ${nomeDoSegredo(rotina.app)}`);
  return fetch(`${origemDoApp(rotina.app)}/api/jobs/${rotina.job}${consulta}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${segredo}` },
    // Uma função na Vercel dura no máximo 300 s.
    signal: AbortSignal.timeout(310_000),
  });
}

/** Rotina simples ou paginada. Devolve um resumo sem conteúdo. */
export async function executar(env, rotina, consumir) {
  if (rotina.loop === "cursor-json") {
    // Agenda: `?cursor=` e `{ hasMore, cursor }` no corpo (era `run-routine-job.mjs`).
    let cursor = null;
    for (let lote = 1; lote <= MAX_LOTES; lote++) {
      const resposta = await chamar(
        env,
        rotina,
        consumir,
        cursor ? `?cursor=${encodeURIComponent(cursor)}` : "",
      );
      if (!resposta.ok) return { ok: false, status: resposta.status, lotes: lote };
      const corpo = await resposta.json();
      if (!corpo.hasMore) return { ok: (corpo.failed ?? 0) === 0, status: 200, lotes: lote };
      if (!corpo.cursor || corpo.cursor === cursor)
        return { ok: false, status: 200, lotes: lote, motivo: "cursor parado" };
      cursor = corpo.cursor;
    }
    return { ok: true, status: 200, lotes: MAX_LOTES, motivo: "continua na próxima hora" };
  }
  if (rotina.loop === "cursor-header") {
    // Missão Saber: `?after=&week=` e os cabeçalhos `x-next-cursor` e
    // `x-report-week` (era `weekly-report-cron.sh`). 503 é lote com entregas
    // pendentes: segue para o próximo e conta como falha no fim.
    let cursor = "";
    let semana = "";
    let falhou = false;
    for (let lote = 1; lote <= MAX_LOTES; lote++) {
      const consulta = cursor
        ? `?after=${encodeURIComponent(cursor)}&week=${encodeURIComponent(semana)}`
        : "";
      const resposta = await chamar(env, rotina, consumir, consulta);
      await resposta.body?.cancel();
      if (resposta.status !== 200 && resposta.status !== 503)
        return { ok: false, status: resposta.status, lotes: lote };
      if (resposta.status === 503) falhou = true;
      semana = resposta.headers.get("x-report-week") ?? "";
      const proximo = resposta.headers.get("x-next-cursor") ?? "";
      if (!semana)
        return { ok: false, status: resposta.status, lotes: lote, motivo: "lote inválido" };
      if (!proximo) return { ok: !falhou, status: resposta.status, lotes: lote };
      if (proximo === cursor)
        return { ok: false, status: resposta.status, lotes: lote, motivo: "cursor parado" };
      cursor = proximo;
    }
    return { ok: !falhou, status: 200, lotes: MAX_LOTES, motivo: "continua na próxima passada" };
  }
  const resposta = await chamar(env, rotina, consumir);
  await resposta.body?.cancel();
  return { ok: resposta.ok, status: resposta.status, lotes: 1 };
}

/** Evento de falha no Sentry, sem conteúdo: app, rotina e status. */
async function avisarSentry(dsn, falhas) {
  if (!dsn || !falhas.length) return;
  const url = new URL(dsn);
  const projeto = url.pathname.replace(/^\//, "");
  const envelope = `${url.protocol}//${url.host}/api/${projeto}/envelope/?sentry_key=${url.username}`;
  const mensagem = `Cron do Informach falhou: ${falhas.map((f) => `${f.app}/${f.job} (${f.status})`).join(", ")}`;
  const corpo = [
    JSON.stringify({ dsn }),
    JSON.stringify({ type: "event" }),
    JSON.stringify({
      message: mensagem,
      level: "error",
      environment: "production",
      tags: { source: "informach-cron" },
      fingerprint: ["informach-cron", ...falhas.map((f) => `${f.app}/${f.job}`).sort()],
    }),
  ].join("\n");
  await fetch(envelope, {
    method: "POST",
    headers: { "Content-Type": "application/x-sentry-envelope" },
    body: corpo,
    signal: AbortSignal.timeout(15_000),
  });
}

export async function passada(quando, env) {
  const consumir = contador();
  const rotinas = rotinasDaPassada(quando);
  // As rotinas são independentes entre si: em paralelo, para a passada inteira
  // caber em poucos minutos e o banco voltar a dormir logo.
  const resultados = await Promise.all(
    rotinas.map(async (rotina) => {
      try {
        return { ...rotina, ...(await executar(env, rotina, consumir)) };
      } catch (erro) {
        return {
          ...rotina,
          ok: false,
          status: 0,
          motivo: erro instanceof Error ? erro.name : "erro",
        };
      }
    }),
  );
  for (const r of resultados)
    console.log(
      JSON.stringify({
        app: r.app,
        job: r.job,
        ok: r.ok,
        status: r.status,
        lotes: r.lotes,
        motivo: r.motivo,
      }),
    );
  const falhas = resultados.filter((r) => !r.ok);
  try {
    await avisarSentry(env.CRON_SENTRY_DSN, falhas);
  } catch {
    console.error("sentry indisponível");
  }
  return resultados;
}

export default {
  async scheduled(evento, env, ctx) {
    ctx.waitUntil(passada(new Date(evento.scheduledTime), env));
  },
};
