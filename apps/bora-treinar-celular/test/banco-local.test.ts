import { describe, expect, it } from "vitest";
import { dadosDoDesafio } from "@/features/desafios/service";
import { buildSteps, seriesPlanejadas, workoutById } from "@/features/treino/catalog/workouts";
import { gerarBackup, juntarBackup } from "~/backup";
import { abrirBanco, consultar } from "~/banco/banco";
import { motorEmMemoria } from "~/banco/memoria";
import { ACESSO_LOCAL, FAMILIA_LOCAL, LIMITE_DE_PERFIS, USUARIO_LOCAL } from "~/local";
import { perfilEscolhido } from "~/perfil-escolhido";
import { challengeAction } from "~/substitutos/features/desafios/actions";
import {
  comecarPerfilAction,
  criarPerfilAction,
  deleteProfileAction,
} from "~/substitutos/features/familia/actions";
import { listProfiles, progressOf } from "~/substitutos/features/familia/repository";
import { saveCustomWorkoutAction } from "~/substitutos/features/meus-treinos/actions";
import { listCustomWorkouts } from "~/substitutos/features/meus-treinos/repository";
import { saveGroupAction, saveSessionAction } from "~/substitutos/features/sessoes/actions";
import {
  achievementsOf,
  sessionById,
  sessionsOf,
  sessoesDoGrupo,
} from "~/substitutos/features/sessoes/repository";

async function perfilPronto(nome = "Helena", ritmo: "comecando" | "as-vezes" = "as-vezes") {
  const criado = await criarPerfilAction({ nome, cor: "#3D7BFF" });
  if (!criado.ok) throw new Error(criado.error);
  const r = await comecarPerfilAction(criado.data.id, { ritmo, minutos: 20, dias: 3 });
  if (!r.ok) throw new Error(r.error);
  return criado.data.id;
}

/** Um treino de agachamentos batendo a meta que o próprio app planeja para o perfil. */
async function sessaoDoPrimeiroTreino(profileId: string, extra: Record<string, unknown> = {}) {
  const levels = await progressOf(USUARIO_LOCAL, profileId);
  const plano = seriesPlanejadas(buildSteps(workoutById("primeiro-treino"), levels));
  const [exerciseId, metas] = [...plano.metas.entries()][0] as [string, number[]];
  const meta = Math.max(...metas);
  return {
    id: crypto.randomUUID(),
    profileId,
    workoutRef: "catalogo:primeiro-treino",
    startedAt: Date.now() - 600_000,
    durationSeconds: 600,
    mode: "camera" as const,
    feeling: "na_medida" as const,
    logs: [
      {
        exerciseId,
        kind: "reps" as const,
        target: meta,
        reps: meta,
        partials: 0,
        holdSeconds: 0,
        seconds: 40,
        issues: {},
      },
    ],
    ...extra,
  };
}

describe("perfis no aparelho", () => {
  it("cria, faz o primeiro acesso com os níveis de partida e lembra o escolhido", async () => {
    const id = await perfilPronto();
    expect(perfilEscolhido()).toBe(id);
    const [perfil] = await listProfiles();
    expect(perfil).toMatchObject({ name: "Helena", intensity: "normal", weeklyGoal: 3 });
    expect(perfil?.onboardedAt).toBeInstanceOf(Date);
    const progresso = await progressOf(USUARIO_LOCAL, id);
    expect(Object.values(progresso).every((p) => p.level === 1)).toBe(true);
  });

  it(`não passa de ${LIMITE_DE_PERFIS} perfis`, async () => {
    for (let i = 0; i < LIMITE_DE_PERFIS; i++)
      await criarPerfilAction({ nome: `P${i}`, cor: "#3D7BFF" });
    const r = await criarPerfilAction({ nome: "Mais um", cor: "#3D7BFF" });
    expect(r).toMatchObject({ ok: false, code: "PROFILE_LIMIT" });
  });

  it("apagar o perfil leva junto os treinos dele", async () => {
    const id = await perfilPronto();
    await saveSessionAction(null, await sessaoDoPrimeiroTreino(id));
    expect(await deleteProfileAction(id)).toMatchObject({ ok: true });
    expect(await consultar("SELECT * FROM sessions")).toHaveLength(0);
    expect(await consultar("SELECT * FROM set_logs")).toHaveLength(0);
    expect(perfilEscolhido()).toBeNull();
  });
});

describe("salvar um treino com o serviço do app web", () => {
  it("grava a sessão, as séries, a conquista e não duplica no reenvio", async () => {
    const id = await perfilPronto();
    const input = await sessaoDoPrimeiroTreino(id);
    const r = await saveSessionAction(null, input);
    expect(r.ok).toBe(true);
    if (!r.ok) return;
    expect(r.data.sessionId).toBe(input.id);
    expect(r.data.achievements.length).toBeGreaterThan(0);
    const salva = await sessionById(USUARIO_LOCAL, input.id);
    expect(salva).toMatchObject({
      workoutName: "Primeiro treino",
      mode: "camera",
      feeling: "na_medida",
    });
    expect(salva?.logs).toHaveLength(1);
    expect(await achievementsOf(USUARIO_LOCAL, id)).toHaveLength(r.data.achievements.length);

    const de_novo = await saveSessionAction(null, input);
    expect(de_novo).toMatchObject({ ok: true, data: { achievements: [] } });
    expect(await sessionsOf(USUARIO_LOCAL, id)).toHaveLength(1);
  });

  it("recusa treino sem nenhuma série feita, sem gravar nada", async () => {
    const id = await perfilPronto();
    const input = await sessaoDoPrimeiroTreino(id);
    input.logs = input.logs.map((l) => ({ ...l, reps: 0 }));
    expect(await saveSessionAction(null, input)).toMatchObject({ ok: false, code: "EMPTY" });
    expect(await consultar("SELECT * FROM sessions")).toHaveLength(0);
  });

  it("treinar junto grava um treino por perfil no mesmo grupo", async () => {
    const a = await perfilPronto("Helena");
    const b = await perfilPronto("Júlio");
    const groupId = crypto.randomUUID();
    const r = await saveGroupAction(null, {
      groupId,
      sessoes: [
        await sessaoDoPrimeiroTreino(a, { groupId }),
        await sessaoDoPrimeiroTreino(b, { groupId }),
      ],
    });
    expect(r.ok).toBe(true);
    expect(await sessoesDoGrupo(USUARIO_LOCAL, groupId)).toHaveLength(2);
  });
});

describe("treinos próprios e desafios", () => {
  it("salva um treino montado e o lista como `meu:`", async () => {
    const r = await saveCustomWorkoutAction({
      name: "Pernas rápidas",
      subtitle: "",
      level: "Iniciante",
      focus: "Força",
      blocks: [{ type: "sets", slot: "agachamento", sets: 2, target: 10, rest: 30 }],
    });
    if (!r.ok) {
      // o formato do bloco segue o editor do app web; se mudar, o teste avisa com a mensagem
      expect(r.error).toBe("");
      return;
    }
    const [treino] = await listCustomWorkouts();
    expect(treino?.id).toBe(`meu:${r.data.id}`);
  });

  it("cria o desafio pessoal da semana e guarda o da família", async () => {
    const id = await perfilPronto();
    const dados = await dadosDoDesafio(USUARIO_LOCAL, id, "America/Sao_Paulo", ACESSO_LOCAL);
    expect(dados.liberado).toBe(true);
    expect(
      await consultar("SELECT * FROM challenges WHERE profile_id IS NOT NULL"),
    ).not.toHaveLength(0);
    const r = await challengeAction({ metric: "treinos", exerciseId: null, target: 5 });
    expect(r.ok).toBe(true);
    const outra = await dadosDoDesafio(USUARIO_LOCAL, id, "America/Sao_Paulo", ACESSO_LOCAL);
    expect(outra.liberado && outra.familia?.desafio).toMatchObject({
      metric: "treinos",
      target: 5,
    });
    expect(FAMILIA_LOCAL).toMatch(/^[0-9a-f-]{36}$/);
  });
});

describe("backup", () => {
  it("leva perfis e treinos para outro aparelho e juntar de novo não duplica", async () => {
    const id = await perfilPronto();
    await saveSessionAction(null, await sessaoDoPrimeiroTreino(id));
    const texto = JSON.stringify(await gerarBackup());

    // o outro celular, com um perfil próprio
    await abrirBanco(motorEmMemoria());
    await perfilPronto("Júlio");
    expect(await juntarBackup(texto)).toEqual({ perfis: 1, treinos: 1 });
    expect((await listProfiles()).map((p) => p.name).sort()).toEqual(["Helena", "Júlio"]);
    expect(await sessionsOf(USUARIO_LOCAL, id)).toHaveLength(1);
    expect(await progressOf(USUARIO_LOCAL, id)).not.toEqual({});
    expect(await juntarBackup(texto)).toEqual({ perfis: 0, treinos: 0 });
  });

  it("recusa arquivo que não é backup", async () => {
    await expect(juntarBackup("{}")).rejects.toThrow("não é um backup");
    await expect(juntarBackup("abc")).rejects.toThrow("não é um backup");
  });
});

describe("sem fila offline no aparelho", () => {
  it("só o erro inesperado vai para a tentativa de novo, e nada fica guardado à parte", async () => {
    const { GUARDAR_NA_FILA, guardarPendente } = await import(
      "~/substitutos/features/sessoes/fila"
    );
    expect([...GUARDAR_NA_FILA]).toEqual(["UNEXPECTED"]);
    await expect(guardarPendente(null, {} as never)).rejects.toThrow();
  });
});
