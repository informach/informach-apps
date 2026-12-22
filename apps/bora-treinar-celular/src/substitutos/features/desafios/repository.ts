import type { Desafio, Metrica } from "@/features/desafios/placar";
import { consultar, executar, primeiro, transacao } from "~/banco/banco";

/**
 * Desafios no aparelho: o pessoal de cada perfil e o da família (`profile_id` nulo), no máximo um
 * de cada por semana, garantido pelos dois índices únicos parciais do esquema.
 */
type Linha = { week_start: string; metric: Metrica; exercise_id: string | null; target: number };
const paraDesafio = (r: Linha): Desafio => ({
  metric: r.metric,
  exerciseId: r.exercise_id,
  target: r.target,
});
const dono = (profileId: string | null) =>
  profileId
    ? { sql: "profile_id = ?", params: [profileId] }
    : { sql: "profile_id IS NULL", params: [] };

export async function challengeOf(
  _userId: string,
  _groupId: string,
  weekStart: string,
  profileId: string | null = null,
): Promise<Desafio | null> {
  const d = dono(profileId);
  const r = await primeiro<Linha>(`SELECT * FROM challenges WHERE ${d.sql} AND week_start = ?`, [
    ...d.params,
    weekStart,
  ]);
  return r ? paraDesafio(r) : null;
}

export async function challengesBetween(
  _userId: string,
  _groupId: string,
  profileId: string | null,
  fromWeek: string,
  toWeek: string,
) {
  const d = dono(profileId);
  const linhas = await consultar<Linha>(
    `SELECT * FROM challenges WHERE ${d.sql} AND week_start >= ? AND week_start < ?
     ORDER BY week_start`,
    [...d.params, fromWeek, toWeek],
  );
  return linhas.map((r) => ({ weekStart: r.week_start, ...paraDesafio(r) }));
}

export async function setChallenge(
  _userId: string,
  _groupId: string,
  weekStart: string,
  desafio: Desafio,
  profileId: string | null = null,
) {
  await transacao(async (tx) => {
    const d = dono(profileId);
    await executar(
      `DELETE FROM challenges WHERE ${d.sql} AND week_start = ?`,
      [...d.params, weekStart],
      tx,
    );
    await executar(
      `INSERT INTO challenges (id, profile_id, week_start, metric, exercise_id, target, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`,
      [
        crypto.randomUUID(),
        profileId,
        weekStart,
        desafio.metric,
        desafio.exerciseId,
        desafio.target,
        Date.now(),
      ],
      tx,
    );
  });
}

export async function createMissingProfileChallenges(
  _userId: string,
  _groupId: string,
  profileId: string,
  semanas: { weekStart: string; desafio: Desafio }[],
) {
  if (!semanas.length) return;
  await transacao(async (tx) => {
    for (const s of semanas)
      await executar(
        `INSERT OR IGNORE INTO challenges (id, profile_id, week_start, metric, exercise_id, target,
           created_at) VALUES (?, ?, ?, ?, ?, ?, ?)`,
        [
          crypto.randomUUID(),
          profileId,
          s.weekStart,
          s.desafio.metric,
          s.desafio.exerciseId,
          s.desafio.target,
          Date.now(),
        ],
        tx,
      );
  });
}

export async function clearChallenge(
  _userId: string,
  _groupId: string,
  weekStart: string,
  profileId: string | null = null,
) {
  const d = dono(profileId);
  await executar(`DELETE FROM challenges WHERE ${d.sql} AND week_start = ?`, [
    ...d.params,
    weekStart,
  ]);
}
