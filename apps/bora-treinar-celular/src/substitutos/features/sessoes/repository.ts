import type { SessaoResumo } from "@/features/conquistas/catalogo";
import type { MelhorMarca } from "@/features/treino/engine/habito";
import type { Feeling } from "@/features/treino/engine/progression";
import type { SetLog } from "@/features/treino/engine/runner";
import { comoBooleano, consultar, executar, type Tx } from "~/banco/banco";

/** Treinos no aparelho: mesmas funções e formatos do repositório web. */
export interface SessionRecord {
  id: string;
  profileId: string;
  workoutRef: string;
  workoutName: string;
  startedAt: number;
  duration: number;
  mode: "camera" | "manual" | "pareado";
  logs: SetLog[];
  feeling?: Feeling | null;
  endedEarly?: boolean;
  groupId?: string | null;
}

type LinhaSessao = {
  id: string;
  profile_id: string;
  workout_ref: string;
  workout_name: string;
  started_at: number;
  duration_seconds: number;
  mode: SessionRecord["mode"];
  feeling: Feeling | null;
  ended_early: number;
  group_id: string | null;
};

type LinhaSerie = {
  session_id: string;
  exercise_id: string;
  kind: SetLog["kind"];
  target: number | null;
  reps: number;
  partials: number;
  hold_seconds: number;
  seconds: number;
  issues: string;
};

const paraSerie = (l: LinhaSerie): SetLog => ({
  exerciseId: l.exercise_id,
  kind: l.kind,
  target: l.target ?? undefined,
  reps: l.reps,
  partials: l.partials,
  holdSeconds: l.hold_seconds,
  seconds: l.seconds,
  issues: JSON.parse(l.issues || "{}") as Record<string, number>,
});

async function comSeries(linhas: LinhaSessao[]): Promise<SessionRecord[]> {
  if (!linhas.length) return [];
  const porSessao = new Map<string, SetLog[]>();
  // em lotes: o SQLite tem limite de parâmetros por comando
  for (let i = 0; i < linhas.length; i += 400) {
    const ids = linhas.slice(i, i + 400).map((l) => l.id);
    const series = await consultar<LinhaSerie>(
      `SELECT * FROM set_logs WHERE session_id IN (${ids.map(() => "?").join(",")})
       ORDER BY session_id, position`,
      ids,
    );
    for (const s of series) {
      const lista = porSessao.get(s.session_id) ?? [];
      lista.push(paraSerie(s));
      porSessao.set(s.session_id, lista);
    }
  }
  return linhas.map((r) => ({
    id: r.id,
    profileId: r.profile_id,
    workoutRef: r.workout_ref,
    workoutName: r.workout_name,
    startedAt: r.started_at,
    duration: r.duration_seconds,
    mode: r.mode,
    logs: porSessao.get(r.id) ?? [],
    feeling: r.feeling ?? null,
    endedEarly: comoBooleano(r.ended_early),
    groupId: r.group_id,
  }));
}

/** Sessões de um perfil, da mais antiga para a mais recente. */
export async function sessionsOf(
  _actorId: string,
  profileId: string,
  opts: { since?: Date; limit?: number } = {},
  _tx?: Tx,
) {
  const linhas = await consultar<LinhaSessao>(
    `SELECT * FROM sessions WHERE profile_id = ? AND started_at >= ?
     ORDER BY started_at DESC LIMIT ?`,
    [profileId, opts.since?.getTime() ?? 0, opts.limit ?? 2000],
  );
  return (await comSeries(linhas)).reverse();
}

export async function resumosDoPerfil(
  _actorId: string,
  profileId: string,
  _tx?: Tx,
): Promise<SessaoResumo[]> {
  const linhas = await consultar<{
    started_at: number;
    duration_seconds: number;
    mode: SessionRecord["mode"];
    reps: number;
    hold_seconds: number;
    best_hold: number;
    com_aviso: number;
  }>(
    `SELECT s.started_at, s.duration_seconds, s.mode,
       coalesce(sum(l.reps), 0) AS reps,
       coalesce(sum(l.hold_seconds), 0) AS hold_seconds,
       coalesce(max(l.hold_seconds), 0) AS best_hold,
       coalesce(max(CASE WHEN l.issues <> '{}' THEN 1 ELSE 0 END), 0) AS com_aviso
     FROM sessions s LEFT JOIN set_logs l ON l.session_id = s.id
     WHERE s.profile_id = ?
     GROUP BY s.id
     ORDER BY s.started_at`,
    [profileId],
  );
  return linhas.map((r) => ({
    startedAt: r.started_at,
    duration: r.duration_seconds,
    mode: r.mode,
    reps: Number(r.reps),
    holdSeconds: Number(r.hold_seconds),
    bestHold: Number(r.best_hold),
    semAvisos: !Number(r.com_aviso),
  }));
}

export async function melhoresAnteriores(
  _actorId: string,
  profileId: string,
  excetoSessao: string,
  antesDe: Date,
  _tx?: Tx,
): Promise<Map<string, MelhorMarca>> {
  const linhas = await consultar<{ exercise_id: string; best_set: number; best_hold: number }>(
    `SELECT l.exercise_id, max(l.reps) AS best_set, max(l.hold_seconds) AS best_hold
     FROM set_logs l JOIN sessions s ON s.id = l.session_id
     WHERE s.profile_id = ? AND s.id <> ? AND s.started_at < ?
     GROUP BY l.exercise_id`,
    [profileId, excetoSessao, antesDe.getTime()],
  );
  return new Map(
    linhas.map((r) => [
      r.exercise_id,
      { bestSet: Number(r.best_set), bestHold: Number(r.best_hold) },
    ]),
  );
}

export async function familySessionsSince(
  _userId: string,
  since: Date,
  until?: Date,
  _groupId?: string,
) {
  const linhas = await consultar<LinhaSessao>(
    `SELECT * FROM sessions WHERE started_at >= ? AND started_at < ? ORDER BY started_at`,
    [since.getTime(), until?.getTime() ?? Number.MAX_SAFE_INTEGER],
  );
  return comSeries(linhas);
}

export async function jaTreinou(_actorId: string, profileId: string) {
  const linhas = await consultar("SELECT 1 FROM sessions WHERE profile_id = ? LIMIT 1", [
    profileId,
  ]);
  return linhas.length > 0;
}

export async function sessionById(_userId: string, id: string) {
  const linhas = await consultar<LinhaSessao>("SELECT * FROM sessions WHERE id = ?", [id]);
  return (await comSeries(linhas))[0] ?? null;
}

/** Grava a sessão; devolve false se o mesmo id já tinha sido gravado (reenvio). */
export async function insertSession(
  tx: Tx,
  _userId: string,
  session: Omit<SessionRecord, "logs"> & { logs: SetLog[] },
) {
  const inseridas = await executar(
    `INSERT OR IGNORE INTO sessions (id, profile_id, workout_ref, workout_name, started_at,
       duration_seconds, mode, feeling, ended_early, group_id, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    [
      session.id,
      session.profileId,
      session.workoutRef,
      session.workoutName,
      session.startedAt,
      session.duration,
      session.mode,
      session.feeling ?? null,
      session.endedEarly ?? false,
      session.groupId ?? null,
      Date.now(),
    ],
    tx,
  );
  if (!inseridas) return false;
  let position = 0;
  for (const l of session.logs)
    await executar(
      `INSERT INTO set_logs (session_id, position, exercise_id, kind, target, reps, partials,
         hold_seconds, seconds, issues)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
      [
        session.id,
        position++,
        l.exerciseId,
        l.kind,
        l.target ?? null,
        l.reps,
        l.partials,
        l.holdSeconds,
        l.seconds,
        JSON.stringify(l.issues ?? {}),
      ],
      tx,
    );
  return true;
}

export async function achievementsOf(_actorId: string, profileId: string, _tx?: Tx) {
  const linhas = await consultar<{
    profile_id: string;
    achievement_id: string;
    session_id: string | null;
    earned_at: number;
  }>("SELECT * FROM achievements WHERE profile_id = ? ORDER BY earned_at", [profileId]);
  return linhas.map((r) => ({
    profileId: r.profile_id,
    achievementId: r.achievement_id,
    sessionId: r.session_id,
    earnedAt: new Date(r.earned_at),
  }));
}

export async function grantAchievements(
  tx: Tx | undefined,
  profileId: string,
  ids: string[],
  sessionId: string | null,
) {
  const ganhas: string[] = [];
  for (const achievementId of ids) {
    const n = await executar(
      `INSERT OR IGNORE INTO achievements (profile_id, achievement_id, session_id, earned_at)
       VALUES (?, ?, ?, ?)`,
      [profileId, achievementId, sessionId, Date.now()],
      tx,
    );
    if (n) ganhas.push(achievementId);
  }
  return ganhas;
}

/** Os treinos de um grupo (treinar junto), na ordem dos perfis. */
export async function sessoesDoGrupo(_userId: string, groupId: string) {
  const linhas = await consultar<LinhaSessao>(
    "SELECT * FROM sessions WHERE group_id = ? ORDER BY profile_id",
    [groupId],
  );
  return comSeries(linhas);
}

export async function volumeDaFamiliaDesde(_userId: string, _groupId: string, since: Date) {
  const linhas = await consultar<{
    id: string;
    profile_id: string;
    started_at: number;
    duration_seconds: number;
    exercise_id: string | null;
    reps: number;
    hold_seconds: number;
  }>(
    `SELECT s.id, s.profile_id, s.started_at, s.duration_seconds, l.exercise_id,
       coalesce(sum(l.reps), 0) AS reps, coalesce(sum(l.hold_seconds), 0) AS hold_seconds
     FROM sessions s LEFT JOIN set_logs l ON l.session_id = s.id
     WHERE s.started_at >= ?
     GROUP BY s.id, l.exercise_id
     ORDER BY s.started_at`,
    [since.getTime()],
  );
  const porSessao = new Map<
    string,
    {
      profileId: string;
      startedAt: number;
      duration: number;
      logs: { exerciseId: string; reps: number; holdSeconds: number }[];
    }
  >();
  for (const r of linhas) {
    const sessao = porSessao.get(r.id) ?? {
      profileId: r.profile_id,
      startedAt: r.started_at,
      duration: r.duration_seconds,
      logs: [],
    };
    porSessao.set(r.id, sessao);
    if (r.exercise_id)
      sessao.logs.push({
        exerciseId: r.exercise_id,
        reps: Number(r.reps),
        holdSeconds: Number(r.hold_seconds),
      });
  }
  return [...porSessao.values()];
}
