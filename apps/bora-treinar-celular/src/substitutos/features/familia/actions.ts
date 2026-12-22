import { z } from "zod";
import { MINUTOS, RITMO_IDS, ritmoPorId } from "@/features/perfil/regras";
import { salvarPreferencias } from "@/features/perfil/repository";
import { comecarPerfil } from "@/features/perfil/service";
import { fusoValido } from "@/lib/datas";
import { executarAcao } from "~/acao";
import { FAMILIA_LOCAL, USUARIO_LOCAL } from "~/local";
import { esquecerPerfil, lembrarPerfil } from "~/perfil-escolhido";
import { criarPerfil, deleteProfile, renomearPerfil, setPreferences } from "./repository";

const respostasSchema = z.object({
  ritmo: z.enum(RITMO_IDS),
  minutos: z
    .number()
    .refine((m) => (MINUTOS as readonly number[]).includes(m), "Tempo inválido.")
    .nullable(),
  dias: z.number().int().min(1, "Pelo menos 1 dia.").max(7, "No máximo 7 dias."),
});

const perfilSchema = z.object({
  nome: z.string().trim().min(1, "Diga o nome.").max(30, "O nome cabe em até 30 letras."),
  cor: z.string().regex(/^#[0-9A-Fa-f]{6}$/, "Escolha uma cor."),
});

/** Cria um perfil com nome e cor e já o escolhe. */
export async function criarPerfilAction(dados: z.input<typeof perfilSchema>) {
  return executarAcao(async () => {
    const { nome, cor } = perfilSchema.parse(dados);
    const id = await criarPerfil(nome, cor);
    lembrarPerfil(id);
    return { id };
  });
}

/** Troca nome, cor e o jeito de treinar (sem mexer nos níveis). */
export async function editarPerfilAction(
  id: string,
  dados: z.input<typeof perfilSchema>,
  jeito: z.input<typeof respostasSchema>,
) {
  return executarAcao(async () => {
    const profileId = z.uuid().parse(id);
    const { nome, cor } = perfilSchema.parse(dados);
    const respostas = respostasSchema.parse(jeito);
    await renomearPerfil(profileId, nome, cor);
    await salvarPreferencias(USUARIO_LOCAL, profileId, {
      intensity: ritmoPorId(respostas.ritmo).intensidade,
      weeklyGoal: respostas.dias,
      minutesPref: respostas.minutos,
    });
  });
}

/** Primeiro acesso do perfil: ritmo, tempo e dias por semana. */
export async function comecarPerfilAction(id: string, respostas: z.input<typeof respostasSchema>) {
  return executarAcao(async () => {
    const profileId = z.uuid().parse(id);
    const r = respostasSchema.parse(respostas);
    await comecarPerfil(USUARIO_LOCAL, FAMILIA_LOCAL, profileId, r);
    lembrarPerfil(profileId);
  });
}

export async function deleteProfileAction(id: string) {
  return executarAcao(async () => {
    const profileId = z.uuid().parse(id);
    await deleteProfile(USUARIO_LOCAL, profileId);
    esquecerPerfil(profileId);
  });
}

export async function selectProfileAction(id: string) {
  return executarAcao(
    async () => {
      lembrarPerfil(z.uuid().parse(id));
    },
    { recarregar: false },
  );
}

export async function forgetProfileAction() {
  esquecerPerfil();
}

const preferencesSchema = z.object({
  timezone: z.string().max(64).refine(fusoValido, "Fuso inválido.").optional(),
  reminderDays: z.number().int().min(0).max(127),
  reminderHour: z.number().int().min(0).max(23),
});

export async function preferencesAction(prefs: z.input<typeof preferencesSchema>) {
  return executarAcao(async () => {
    await setPreferences(USUARIO_LOCAL, preferencesSchema.parse(prefs));
  });
}
