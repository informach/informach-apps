import { type CustomWorkoutInput, toWorkout } from "@/features/meus-treinos/schema";
import type { Workout } from "@/features/treino/catalog/workouts";
import { assertAllowed } from "@/lib/errors";
import { consultar, executar, primeiro, type Tx, transacao } from "~/banco/banco";

export const MAX_CUSTOM_WORKOUTS = 30;

type Linha = {
  id: string;
  name: string;
  subtitle: string;
  level: string;
  focus: string;
  blocks: string;
};
const paraTreino = (r: Linha) => toWorkout({ ...r, blocks: JSON.parse(r.blocks) as unknown });

export async function listCustomWorkouts(_userId?: string): Promise<Workout[]> {
  const linhas = await consultar<Linha>("SELECT * FROM custom_workouts ORDER BY updated_at DESC");
  return linhas.flatMap((r) => {
    const w = paraTreino(r);
    return w ? [w] : [];
  });
}

export async function customWorkout(
  _userId: string,
  id: string,
  _tx?: Tx,
): Promise<Workout | null> {
  const r = await primeiro<Linha>("SELECT * FROM custom_workouts WHERE id = ?", [id]);
  return r ? paraTreino(r) : null;
}

export async function saveCustomWorkout(
  _userId: string,
  _familyGroupId: string,
  input: CustomWorkoutInput,
  id?: string,
): Promise<string> {
  return transacao(async (tx) => {
    const agora = Date.now();
    const campos = [
      input.name,
      input.subtitle,
      input.level,
      input.focus,
      JSON.stringify(input.blocks),
    ];
    if (id) {
      const n = await executar(
        `UPDATE custom_workouts SET name = ?, subtitle = ?, level = ?, focus = ?, blocks = ?,
           updated_at = ? WHERE id = ?`,
        [...campos, agora, id],
        tx,
      );
      assertAllowed(n, "WORKOUT", "Treino não encontrado.");
      return id;
    }
    const total = await primeiro<{ total: number }>(
      "SELECT count(*) AS total FROM custom_workouts",
    );
    assertAllowed(
      (total?.total ?? 0) < MAX_CUSTOM_WORKOUTS,
      "WORKOUT_LIMIT",
      `Cabem até ${MAX_CUSTOM_WORKOUTS} treinos próprios. Apague algum para criar outro.`,
    );
    const novo = crypto.randomUUID();
    await executar(
      `INSERT INTO custom_workouts (id, name, subtitle, level, focus, blocks, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
      [novo, ...campos, agora, agora],
      tx,
    );
    return novo;
  });
}

export async function deleteCustomWorkout(_userId: string, id: string) {
  const n = await executar("DELETE FROM custom_workouts WHERE id = ?", [id]);
  assertAllowed(n, "WORKOUT", "Treino não encontrado.");
}
