import { describe, expect, it } from "vitest";
import {
  failureText,
  type LastRun,
  lateAfterMinutes,
  ROUTINES,
  routineState,
  routinesForDeployment,
  summaryText,
} from "./routines";

const now = new Date("2026-10-17T15:00:00Z");
const every5 = {
  app: "cozya",
  job: "email-retry",
  label: "x",
  intervalMinutes: 5,
  schedule: "a cada 5 minutos",
};
const daily = { ...every5, job: "billing-reconcile", intervalMinutes: 24 * 60 };
const hourly = { ...every5, job: "cozya-retention", intervalMinutes: 60 };
const sixHours = { ...every5, job: "billing-dunning", intervalMinutes: 6 * 60 };

function routine(app: string, job: string) {
  const found = ROUTINES.find((item) => item.app === app && item.job === job);
  if (!found) throw new Error(`rotina ${app}/${job} fora do catálogo`);
  return found;
}

function run(minutesAgo: number, overrides: Partial<LastRun> = {}): LastRun {
  const startedAt = new Date(now.getTime() - minutesAgo * 60_000);
  return {
    startedAt,
    finishedAt: new Date(startedAt.getTime() + 2000),
    ok: true,
    errorName: null,
    summary: {},
    ...overrides,
  };
}

describe("situação das rotinas", () => {
  it("rotina de até uma hora atrasa depois de duas vezes e meia a frequência", () => {
    expect(routineState(every5, run(12), now)).toBe("ok");
    expect(routineState(every5, run(13), now)).toBe("late");
    expect(lateAfterMinutes(hourly)).toBe(150);
  });

  it("rotina diária atrasa com 26 horas, e a de seis horas com oito", () => {
    expect(lateAfterMinutes(daily)).toBe(26 * 60);
    expect(routineState(daily, run(25 * 60), now)).toBe("ok");
    expect(routineState(daily, run(27 * 60), now)).toBe("late");
    expect(lateAfterMinutes(sixHours)).toBe(8 * 60);
  });

  it("rotina de segunda e terça atrasa com oito dias, não com dezessete", () => {
    const weekly = routine("missao-saber", "weekly-report");
    // De terça a segunda são seis dias: ainda em dia.
    expect(routineState(weekly, run(6 * 24 * 60), now)).toBe("ok");
    expect(routineState(weekly, run(8 * 24 * 60 + 1), now)).toBe("late");
    expect(lateAfterMinutes(routine("admin", "admin-weekly"))).toBe(8 * 24 * 60);
  });

  it("execução sem fim para no meio pelo tempo máximo da rotina, não pela frequência", () => {
    const weekly = routine("missao-saber", "weekly-report");
    expect(routineState(weekly, run(50, { finishedAt: null, ok: null }), now)).toBe("running");
    expect(routineState(weekly, run(61, { finishedAt: null, ok: null }), now)).toBe("interrupted");
    // Antes, uma rotina semanal ficava "em execução" por uma semana inteira.
    const adminWeekly = routine("admin", "admin-weekly");
    expect(routineState(adminWeekly, run(31, { finishedAt: null, ok: null }), now)).toBe(
      "interrupted",
    );
    expect(routineState(daily, run(31, { finishedAt: null, ok: null }), now)).toBe("interrupted");
  });

  it("mostra falha recente e execução sem fim", () => {
    expect(routineState(every5, run(3, { ok: false, errorName: "Http503" }), now)).toBe("failed");
    expect(routineState(every5, run(2, { finishedAt: null, ok: null }), now)).toBe("running");
    expect(routineState(every5, run(45, { finishedAt: null, ok: null }), now)).toBe("interrupted");
  });

  it("diferencia rotina parada de propósito de rotina que nunca rodou", () => {
    expect(routineState(every5, null, now)).toBe("never");
    expect(routineState({ ...every5, pausedNote: "Parada." }, null, now)).toBe("paused");
    // Ligada de novo: volta a ser avaliada pelas execuções.
    expect(routineState({ ...every5, pausedNote: "Parada." }, run(1), now)).toBe("ok");
  });

  it("a conciliação da Suíte Edi, ligada com a cobrança, sem registro é nunca rodou", () => {
    const edi = routine("edi", "reconcile");
    expect(edi.pausedNote).toBeUndefined();
    expect(routineState(edi, null, now)).toBe("never");
    expect(ROUTINES.filter((item) => item.app === "edi" && item.pausedNote)).toEqual([]);
  });

  it("mantém os jobs Compasso preparados visíveis e não oculta falhas depois da primeira execução", () => {
    const prepared = ROUTINES.filter((item) => item.pausedNote && item.app !== "recreio");
    expect(prepared).toHaveLength(8);
    expect(prepared.filter((item) => item.job === "account-departure")).toHaveLength(5);
    expect(prepared.filter((item) => item.app === "conta").map((item) => item.job)).toEqual([
      "account-maintenance",
      "billing",
    ]);
    for (const item of prepared) {
      expect(routineState(item, null, now)).toBe("paused");
      expect(routineState(item, run(0, { ok: false }), now)).toBe("failed");
      expect(routineState(item, run(lateAfterMinutes(item) + 1), now)).toBe("late");
    }
  });

  it("segue o Worker: de hora em hora só o urgente, o resto de seis em seis horas", () => {
    const interval = (app: string, job: string) => routine(app, job).intervalMinutes;
    const hourly: Array<[string, string]> = [
      ["agenda-da-turma", "agenda-routine"],
      ["agenda-da-turma", "email-retry"],
      ["dia-de-estrela", "alertas"],
      ["bora-treinar", "lembretes"],
      ["cozya", "account-departure"],
    ];
    const everySixHours: Array<[string, string]> = [
      ["cozya", "email-retry"],
      ["cozya", "email-recover-stale"],
      ["agenda-da-turma", "email-recover-stale"],
      ["conta", "billing"],
      ["conta", "account-maintenance"],
      ["admin", "admin-watch"],
      ["edi", "reconcile"],
      ["recreio", "manutencao"],
    ];
    for (const [app, job] of hourly) expect(interval(app, job), `${app}/${job}`).toBe(60);
    for (const [app, job] of everySixHours)
      expect(interval(app, job), `${app}/${job}`).toBe(6 * 60);
  });

  it("mantém a manutenção do Recreio aguardando o deploy fechado", () => {
    expect(routineState(routine("recreio", "manutencao"), null, now)).toBe("paused");
  });

  it("aposenta a cobrança por app no corte e mantém os outros domínios e o Edi", () => {
    const active = routinesForDeployment(true);
    expect(active.filter((row) => row.job.startsWith("billing"))).toEqual([
      expect.objectContaining({ app: "conta", job: "billing" }),
    ]);
    expect(active.find((row) => row.app === "edi" && row.job === "reconcile")).toBeTruthy();
    for (const job of [
      "weekly-report",
      "lembretes",
      "agenda-routine",
      "cozya-retention",
      "email-retry",
      "auth-cleanup",
    ])
      expect(active.some((row) => row.job === job)).toBe(true);
    expect(
      active.find((row) => row.app === "recreio" && row.job === "manutencao")?.pausedNote,
    ).toBeTruthy();
    // O backup do Recreio era um serviço do Railway; a cópia diária do banco inteiro
    // passou para o GitHub Actions e não grava em `ops.job_runs`.
    expect(active.some((row) => row.app === "recreio" && row.job === "backup")).toBe(false);
    // Nada mais roda em menos de uma hora: o banco do plano gratuito precisa dormir.
    expect(Math.min(...active.map((row) => row.intervalMinutes))).toBe(60);
    expect(active.find((row) => row.app === "conta")?.pausedNote).toBeUndefined();
    expect(routinesForDeployment(false)).toBe(ROUTINES);
  });

  it("escreve a falha e o resumo em português, sem texto livre", () => {
    expect(failureText("Http503")).toBe("respondeu 503");
    expect(failureText("PostgresError")).toBe("falhou com PostgresError");
    expect(failureText(null)).toBe("falhou");
    expect(summaryText({ released: 1, retried: 2, mystery: 9 })).toBe("1 liberada, 2 reenviados");
    expect(summaryText({ ok: true })).toBe("sem números");
  });

  it("não repete rotina no catálogo", () => {
    const keys = ROUTINES.map((routine) => `${routine.app}/${routine.job}`);
    expect(new Set(keys).size).toBe(keys.length);
  });
});
