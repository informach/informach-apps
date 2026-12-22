import { z } from "zod";
import { groupInputSchema, sessionInputSchema } from "@/features/sessoes/schema";
import { acceptSuggestion, saveGroupSession, saveSession } from "@/features/sessoes/service";
import { CHAINS } from "@/features/treino/catalog/catalog";
import { FUSO_PADRAO } from "@/lib/datas";
import { executarAcao } from "~/acao";
import { FAMILIA_LOCAL, USUARIO_LOCAL } from "~/local";
import { getFamily } from "../familia/repository";

/**
 * As actions do treino, gravando no aparelho com o mesmo serviço do app web (metas conferidas,
 * trilhas, conquistas). O `scope` que o player manda não importa aqui: o aparelho é a família.
 */
const fuso = async () => (await getFamily())?.timezone ?? FUSO_PADRAO;

export async function saveSessionAction(_rawContext: unknown, input: unknown) {
  return executarAcao(async () =>
    saveSession(USUARIO_LOCAL, FAMILIA_LOCAL, sessionInputSchema.parse(input), await fuso()),
  );
}

export async function saveGroupAction(_rawContext: unknown, input: unknown) {
  return executarAcao(async () =>
    saveGroupSession(USUARIO_LOCAL, FAMILIA_LOCAL, groupInputSchema.parse(input), await fuso()),
  );
}

export async function acceptSuggestionAction(profileId: string, chainId: string) {
  return executarAcao(async () => {
    const id = z.uuid().parse(profileId);
    const chain = z.enum(CHAINS.map((c) => c.id) as [string, ...string[]]).parse(chainId);
    await acceptSuggestion(USUARIO_LOCAL, FAMILIA_LOCAL, id, chain);
  });
}

/** Sem servidor não há fila antiga para recuperar. */
export async function recoverLegacyQueueAction(_rawContext: unknown, _rawCandidates: unknown) {
  return executarAcao(async () => [] as never[], { recarregar: false });
}
