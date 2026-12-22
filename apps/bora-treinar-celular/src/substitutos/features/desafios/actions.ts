import { z } from "zod";
import { METRICAS } from "@/features/desafios/placar";
import { EXERCISES } from "@/features/treino/catalog/catalog";
import { FUSO_PADRAO, inicioDaSemana } from "@/lib/datas";
import { AppError } from "@/lib/errors";
import { executarAcao } from "~/acao";
import { FAMILIA_LOCAL, USUARIO_LOCAL } from "~/local";
import { getFamily } from "../familia/repository";
import { clearChallenge, setChallenge } from "./repository";

const desafioSchema = z
  .object({
    metric: z.enum(METRICAS),
    exerciseId: z.string().nullable(),
    target: z
      .number({ error: "Digite a meta da semana." })
      .int("Use só números inteiros na meta.")
      .min(1, "A meta precisa ser de pelo menos 1.")
      .max(100000, "A meta pode ir até 100.000."),
  })
  .refine(
    (d) =>
      d.metric === "exercicio"
        ? EXERCISES.some((e) => e.id === d.exerciseId && e.rule.kind === "reps")
        : d.exerciseId === null,
    "Escolha um exercício de repetições para a meta.",
  );

/** Cria ou troca o desafio da família desta semana; `null` encerra. */
export async function challengeAction(input: unknown) {
  return executarAcao(async () => {
    const semana = inicioDaSemana(new Date(), (await getFamily())?.timezone ?? FUSO_PADRAO);
    if (input === null) await clearChallenge(USUARIO_LOCAL, FAMILIA_LOCAL, semana);
    else {
      const desafio = desafioSchema.safeParse(input);
      if (!desafio.success)
        throw new AppError("INPUT", desafio.error.issues[0]?.message ?? "Confira a meta.");
      await setChallenge(USUARIO_LOCAL, FAMILIA_LOCAL, semana, desafio.data);
    }
  });
}
