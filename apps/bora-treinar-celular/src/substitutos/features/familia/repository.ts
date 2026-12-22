import type { Intensidade } from "@/features/treino/catalog/workouts";
import type { ProgressMap } from "@/features/treino/engine/progression";
import { assertAllowed } from "@/lib/errors";
import { comoBooleano, consultar, executar, primeiro, type Tx, transacao } from "~/banco/banco";
import { FAMILIA_LOCAL, LIMITE_DE_PERFIS } from "~/local";

/** Repositório da família no aparelho: mesmas funções e formatos do repositório web. */
export type { Tx };

export function inTransaction<T>(operation: (tx: Tx) => Promise<T>) {
  return transacao(operation);
}

export async function ensureFamily(_userId?: string, _tx?: Tx): Promise<void> {}

export interface FamiliaLocal {
  reminderDays: number;
  reminderHour: number;
  timezone: string;
}

export async function getFamily(_userId?: string): Promise<FamiliaLocal | null> {
  const r = await primeiro<{ reminder_days: number; reminder_hour: number; timezone: string }>(
    "SELECT reminder_days, reminder_hour, timezone FROM families WHERE id = 1",
  );
  return r
    ? { reminderDays: r.reminder_days, reminderHour: r.reminder_hour, timezone: r.timezone }
    : null;
}

export interface ProfileRow {
  id: string;
  name: string;
  color: string;
  groupId: string;
  personId: string;
  canWrite: boolean;
  canManage: boolean;
  createdAt: Date;
  accessEnabled: boolean;
  intensity: Intensidade;
  weeklyGoal: number;
  minutesPref: number | null;
  onboardedAt: Date | null;
}

type LinhaPerfil = {
  id: string;
  name: string;
  color: string;
  intensity: Intensidade;
  weekly_goal: number;
  minutes_pref: number | null;
  onboarded_at: number | null;
  created_at: number;
};

const paraPerfil = (r: LinhaPerfil): ProfileRow => ({
  id: r.id,
  name: r.name,
  color: r.color,
  groupId: FAMILIA_LOCAL,
  personId: r.id,
  canWrite: true,
  canManage: true,
  createdAt: new Date(r.created_at),
  accessEnabled: true,
  intensity: r.intensity,
  weeklyGoal: r.weekly_goal,
  minutesPref: r.minutes_pref,
  onboardedAt: r.onboarded_at === null ? null : new Date(r.onboarded_at),
});

export async function listProfiles(_userId?: string, _groupId?: string): Promise<ProfileRow[]> {
  const linhas = await consultar<LinhaPerfil>("SELECT * FROM profiles ORDER BY created_at, id");
  return linhas.map(paraPerfil);
}

export async function enabledTrainerIds(
  _actorId: string,
  _groupId: string,
  limit: number,
  _tx?: Tx,
) {
  const linhas = await consultar<{ id: string }>(
    "SELECT id FROM profiles ORDER BY created_at, id LIMIT ?",
    [limit],
  );
  return linhas.map((l) => l.id);
}

/** Cria um perfil com nome e cor (no app web, a pessoa vem da central). */
export async function criarPerfil(nome: string, cor: string): Promise<string> {
  return transacao(async (tx) => {
    const total = await primeiro<{ total: number }>("SELECT count(*) AS total FROM profiles");
    assertAllowed(
      (total?.total ?? 0) < LIMITE_DE_PERFIS,
      "PROFILE_LIMIT",
      `Cabem até ${LIMITE_DE_PERFIS} perfis neste aparelho.`,
    );
    const id = crypto.randomUUID();
    await executar(
      "INSERT INTO profiles (id, name, color, created_at) VALUES (?, ?, ?, ?)",
      [id, nome, cor, Date.now()],
      tx,
    );
    return id;
  });
}

export async function renomearPerfil(id: string, nome: string, cor: string) {
  const n = await executar("UPDATE profiles SET name = ?, color = ? WHERE id = ?", [nome, cor, id]);
  assertAllowed(n, "PROFILE", "Perfil não encontrado.");
}

export async function deleteProfile(_userId: string, id: string) {
  const n = await executar("DELETE FROM profiles WHERE id = ?", [id]);
  assertAllowed(n, "PROFILE", "Perfil não disponível.");
}

export async function lockProfile(
  _tx: Tx,
  _actorId: string,
  profileId: string,
): Promise<{ intensity: Intensidade; weeklyGoal: number }> {
  const r = await primeiro<{ intensity: string; weekly_goal: number }>(
    "SELECT intensity, weekly_goal FROM profiles WHERE id = ?",
    [profileId],
  );
  assertAllowed(r, "PROFILE", "Perfil não encontrado.");
  return {
    intensity: r.intensity === "leve" || r.intensity === "forte" ? r.intensity : "normal",
    weeklyGoal: Number(r.weekly_goal ?? 3),
  };
}

export async function progressOf(
  _actorId: string,
  profileId: string,
  _tx?: Tx,
): Promise<ProgressMap> {
  const linhas = await consultar<{
    chain_id: string;
    level: number;
    bonus: number;
    streak: number;
    struggle: number;
  }>("SELECT chain_id, level, bonus, streak, struggle FROM chain_progress WHERE profile_id = ?", [
    profileId,
  ]);
  return Object.fromEntries(
    linhas.map((r) => [
      r.chain_id,
      { level: r.level, bonus: r.bonus, streak: r.streak, struggle: r.struggle },
    ]),
  );
}

export async function saveProgress(profileId: string, progress: ProgressMap, tx?: Tx) {
  const agora = Date.now();
  for (const [chainId, st] of Object.entries(progress))
    await executar(
      `INSERT INTO chain_progress (profile_id, chain_id, level, bonus, streak, struggle, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT (profile_id, chain_id) DO UPDATE SET
         level = excluded.level, bonus = excluded.bonus, streak = excluded.streak,
         struggle = excluded.struggle, updated_at = excluded.updated_at`,
      [profileId, chainId, st.level, st.bonus, st.streak, st.struggle ?? 0, agora],
      tx,
    );
}

export async function setTimezone(_userId: string, fuso: string) {
  await executar("UPDATE families SET timezone = ? WHERE id = 1", [fuso]);
}

export async function setPreferences(
  _userId: string,
  prefs: { reminderDays: number; reminderHour: number; timezone?: string },
) {
  await executar(
    "UPDATE families SET reminder_days = ?, reminder_hour = ?, timezone = coalesce(?, timezone) WHERE id = 1",
    [prefs.reminderDays, prefs.reminderHour, prefs.timezone ?? null],
  );
}

export { comoBooleano };
