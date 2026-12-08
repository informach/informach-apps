/**
 * O que roda em cada passada do Worker, a partir da hora (UTC) da passada.
 *
 * Tudo cai no minuto 0 de cada hora, de propósito: o banco do plano gratuito
 * do Neon dorme depois de 5 minutos sem uso e cobra horas de computação
 * acordado. Uma passada por hora, com todas as rotinas juntas, acorda o banco
 * uma vez só. As cadências esperadas pelo Bastidores estão em
 * `apps/admin/src/features/operations/routines.ts`; mudou aqui, mude lá.
 *
 * `app` é o projeto (e o segredo `CRON_SECRET_<APP>`); `loop` diz como seguir
 * os lotes de uma rotina paginada.
 */

/** @typedef {"cursor-json" | "cursor-header" | undefined} Loop */
/** @typedef {{ app: string, job: string, loop?: Loop }} Rotina */

/** Rotinas de hora em hora (no Railway eram a cada 5, 30 ou 60 minutos). */
const DE_HORA_EM_HORA = /** @type {Rotina[]} */ ([
  { app: "cozya", job: "email-retry" },
  { app: "agenda-da-turma", job: "email-retry" },
  { app: "cozya", job: "email-recover-stale" },
  { app: "agenda-da-turma", job: "email-recover-stale" },
  { app: "cozya", job: "account-departure" },
  { app: "agenda-da-turma", job: "account-departure" },
  { app: "missao-saber", job: "account-departure" },
  { app: "bora-treinar", job: "account-departure" },
  { app: "dia-de-estrela", job: "account-departure" },
  { app: "conta", job: "billing" },
  { app: "conta", job: "account-maintenance" },
  { app: "admin", job: "admin-watch" },
  { app: "agenda-da-turma", job: "agenda-routine", loop: "cursor-json" },
  { app: "dia-de-estrela", job: "alertas" },
  { app: "bora-treinar", job: "lembretes" },
  { app: "edi", job: "reconcile" },
  { app: "recreio", job: "manutencao" },
]);

/** Uma vez por dia, às 04:00 UTC (01:00 em Brasília), como no Railway. */
const DIARIAS = /** @type {Rotina[]} */ ([
  { app: "cozya", job: "auth-cleanup" },
  { app: "cozya", job: "email-suppression-sync" },
  { app: "cozya", job: "cozya-retention" },
]);

/**
 * Segunda e terça (a terça repete o que falhou na segunda), nos horários do
 * Railway: o resumo da equipe às 11:00 UTC e o das famílias às 12:00 UTC.
 */
const SEMANAIS = /** @type {{ hora: number, rotina: Rotina }[]} */ ([
  { hora: 11, rotina: { app: "admin", job: "admin-weekly" } },
  { hora: 12, rotina: { app: "missao-saber", job: "weekly-report", loop: "cursor-header" } },
]);

/**
 * @param {Date} quando hora da passada (`scheduledTime` do evento)
 * @returns {Rotina[]}
 */
export function rotinasDaPassada(quando) {
  const hora = quando.getUTCHours();
  const dia = quando.getUTCDay();
  const rotinas = [...DE_HORA_EM_HORA];
  if (hora === 4) rotinas.push(...DIARIAS);
  if (dia === 1 || dia === 2)
    for (const semanal of SEMANAIS) if (semanal.hora === hora) rotinas.push(semanal.rotina);
  return rotinas;
}

/** Nome do segredo de uma app: `conta` → `CRON_SECRET_CONTA`. */
export function nomeDoSegredo(app) {
  return `CRON_SECRET_${app.toUpperCase().replaceAll("-", "_")}`;
}

/** Endereço público de cada app. */
export function origemDoApp(app) {
  return `https://${app}.informach.com.br`;
}

/** Todas as apps que alguma passada chama, para conferir os segredos. */
export const APPS_DO_CRON = [
  ...new Set([...DE_HORA_EM_HORA, ...DIARIAS, ...SEMANAIS.map((s) => s.rotina)].map((r) => r.app)),
].sort();
