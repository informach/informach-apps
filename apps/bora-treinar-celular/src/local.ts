import type { Access } from "@/features/acesso/policy";

/**
 * Um aparelho é uma família, sem conta. Os serviços do app web pedem o id de quem usa e o da
 * família; aqui eles são fixos e só servem para manter as mesmas assinaturas.
 */
export const USUARIO_LOCAL = "aparelho";
export const FAMILIA_LOCAL = "00000000-0000-4000-8000-000000000001";
export const NOME_DA_FAMILIA = "Nossa família";
export const LIMITE_DE_PERFIS = 4;

/** Tudo liberado: é o app da própria família. */
export const ACESSO_LOCAL: Access = {
  subscribed: true,
  unlocked: true,
  trial: { active: false, endsAt: null, started: false },
  tier: "family",
  profileLimit: LIMITE_DE_PERFIS,
};

export const CORES_DOS_PERFIS = ["#3D7BFF", "#FF7A45", "#B07CFF", "#2EC4B6", "#FF5A8A", "#FFB547"];
