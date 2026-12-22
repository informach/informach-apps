import { z } from "zod";
import { customWorkoutSchema } from "@/features/meus-treinos/schema";
import { executarAcao } from "~/acao";
import { FAMILIA_LOCAL, USUARIO_LOCAL } from "~/local";
import { deleteCustomWorkout, saveCustomWorkout } from "./repository";

export async function saveCustomWorkoutAction(input: unknown, id?: string) {
  return executarAcao(async () => {
    const workout = customWorkoutSchema.parse(input);
    const workoutId = z.uuid().optional().parse(id);
    return { id: await saveCustomWorkout(USUARIO_LOCAL, FAMILIA_LOCAL, workout, workoutId) };
  });
}

export async function deleteCustomWorkoutAction(id: string) {
  return executarAcao(async () => {
    await deleteCustomWorkout(USUARIO_LOCAL, z.uuid().parse(id));
  });
}
