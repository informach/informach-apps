import { z } from "zod";
import { AppError } from "@/lib/errors";
import { consultar, executar, primeiro, transacao } from "~/banco/banco";
import { LIMITE_DE_PERFIS } from "~/local";

/**
 * Backup num arquivo JSON com as tabelas do aparelho. Juntar um backup nunca apaga nada: traz o que
 * falta (perfis, treinos, conquistas, desafios) e, nos níveis e nos treinos próprios, fica com o
 * que foi mudado por último. Assim o mesmo arquivo serve para trocar de celular e para levar os
 * perfis para o celular de outra pessoa da casa.
 */
const TABELAS = {
  profiles: [
    "id",
    "name",
    "color",
    "intensity",
    "weekly_goal",
    "minutes_pref",
    "onboarded_at",
    "created_at",
  ],
  chain_progress: ["profile_id", "chain_id", "level", "bonus", "streak", "struggle", "updated_at"],
  sessions: [
    "id",
    "profile_id",
    "workout_ref",
    "workout_name",
    "started_at",
    "duration_seconds",
    "mode",
    "feeling",
    "ended_early",
    "group_id",
    "created_at",
  ],
  set_logs: [
    "session_id",
    "position",
    "exercise_id",
    "kind",
    "target",
    "reps",
    "partials",
    "hold_seconds",
    "seconds",
    "issues",
  ],
  custom_workouts: [
    "id",
    "name",
    "subtitle",
    "level",
    "focus",
    "blocks",
    "created_at",
    "updated_at",
  ],
  challenges: ["id", "profile_id", "week_start", "metric", "exercise_id", "target", "created_at"],
  achievements: ["profile_id", "achievement_id", "session_id", "earned_at"],
} as const;
type Tabela = keyof typeof TABELAS;
const ORDEM = Object.keys(TABELAS) as Tabela[];

/** Na hora de juntar: o que fazer quando a linha já existe. */
const CONFLITO: Partial<Record<Tabela, string>> = {
  chain_progress: `ON CONFLICT (profile_id, chain_id) DO UPDATE SET level = excluded.level,
    bonus = excluded.bonus, streak = excluded.streak, struggle = excluded.struggle,
    updated_at = excluded.updated_at WHERE excluded.updated_at > chain_progress.updated_at`,
  custom_workouts: `ON CONFLICT (id) DO UPDATE SET name = excluded.name,
    subtitle = excluded.subtitle, level = excluded.level, focus = excluded.focus,
    blocks = excluded.blocks, updated_at = excluded.updated_at
    WHERE excluded.updated_at > custom_workouts.updated_at`,
};

const valor = z.union([z.string(), z.number(), z.null()]);
const backupSchema = z.object({
  app: z.literal("bora-treinar"),
  versao: z.literal(1),
  exportadoEm: z.number(),
  tabelas: z.object(
    Object.fromEntries(
      ORDEM.map((t) => [t, z.array(z.record(z.string(), valor)).max(200_000)]),
    ) as {
      [K in Tabela]: z.ZodArray<z.ZodRecord<z.ZodString, typeof valor>>;
    },
  ),
});
export type Backup = z.infer<typeof backupSchema>;

export async function gerarBackup(): Promise<Backup> {
  const tabelas = {} as Backup["tabelas"];
  for (const t of ORDEM)
    tabelas[t] = (await consultar(
      `SELECT ${TABELAS[t].join(", ")} FROM ${t}`,
    )) as Backup["tabelas"][Tabela];
  return { app: "bora-treinar", versao: 1, exportadoEm: Date.now(), tabelas };
}

export interface Resultado {
  perfis: number;
  treinos: number;
}

/** Junta um backup ao que já está no aparelho; devolve quantos perfis e treinos chegaram. */
export async function juntarBackup(texto: string): Promise<Resultado> {
  let bruto: unknown;
  try {
    bruto = JSON.parse(texto);
  } catch {
    throw new AppError("BACKUP", "Este arquivo não é um backup do Bora Treinar.");
  }
  const lido = backupSchema.safeParse(bruto);
  if (!lido.success) throw new AppError("BACKUP", "Este arquivo não é um backup do Bora Treinar.");
  const antes = await contar();
  await transacao(async (tx) => {
    for (const t of ORDEM) {
      const colunas = TABELAS[t];
      const sql = `INSERT ${CONFLITO[t] ? "" : "OR IGNORE "}INTO ${t} (${colunas.join(", ")})
        VALUES (${colunas.map(() => "?").join(", ")}) ${CONFLITO[t] ?? ""}`;
      for (const linha of lido.data.tabelas[t])
        await executar(
          sql,
          colunas.map((c) => linha[c] ?? null),
          tx,
        );
    }
    const total = await primeiro<{ n: number }>("SELECT count(*) AS n FROM profiles");
    if ((total?.n ?? 0) > LIMITE_DE_PERFIS)
      throw new AppError(
        "PROFILE_LIMIT",
        `Juntando este backup, o aparelho ficaria com mais de ${LIMITE_DE_PERFIS} perfis. Apague algum perfil antes.`,
      );
  });
  const depois = await contar();
  return { perfis: depois.perfis - antes.perfis, treinos: depois.treinos - antes.treinos };
}

async function contar(): Promise<Resultado> {
  const r = await primeiro<{ perfis: number; treinos: number }>(
    "SELECT (SELECT count(*) FROM profiles) AS perfis, (SELECT count(*) FROM sessions) AS treinos",
  );
  return { perfis: Number(r?.perfis ?? 0), treinos: Number(r?.treinos ?? 0) };
}
