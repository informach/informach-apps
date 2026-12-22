import type { Access } from "@/features/acesso/policy";
import { assertAllowed } from "@/lib/errors";
import type { Tx } from "~/banco/banco";
import { ACESSO_LOCAL } from "~/local";
import { enabledTrainerIds } from "./repository";

/** No aparelho, tudo é liberado; confere só que os perfis existem. */
export async function lockTrainerUse(
  tx: Tx,
  actorId: string,
  groupId: string,
  ids: string[],
): Promise<Access> {
  const existentes = new Set(
    await enabledTrainerIds(actorId, groupId, ACESSO_LOCAL.profileLimit, tx),
  );
  assertAllowed(
    ids.every((id) => existentes.has(id)),
    "PROFILE",
    "Perfil não encontrado neste aparelho.",
  );
  return ACESSO_LOCAL;
}
