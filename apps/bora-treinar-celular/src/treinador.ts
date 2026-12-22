import { redirect } from "~/shims/next-navigation";
import { getFamily, listProfiles } from "~/substitutos/features/familia/repository";
import { ACESSO_LOCAL, FAMILIA_LOCAL, NOME_DA_FAMILIA, USUARIO_LOCAL } from "./local";
import { perfilEscolhido } from "./perfil-escolhido";

/** O `currentTrainer` do app web: a família do aparelho e o perfil escolhido. */
export async function treinador() {
  const [linhas, family] = await Promise.all([listProfiles(), getFamily()]);
  const profiles = linhas.map((p) => ({ ...p, allowed: true }));
  const escolhido = perfilEscolhido();
  const profile = profiles.find((p) => p.id === escolhido) ?? null;
  return {
    user: { id: USUARIO_LOCAL },
    profiles,
    profile,
    access: ACESSO_LOCAL,
    family,
    group: { id: FAMILIA_LOCAL, name: NOME_DA_FAMILIA },
  };
}

/** Para as telas de treino: sem perfil escolhido, volta à escolha. */
export async function exigirTreinador() {
  const t = await treinador();
  if (!t.profile) redirect("/perfis");
  return { ...t, profile: t.profile };
}
