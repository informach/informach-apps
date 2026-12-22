import { Download, Lock } from "lucide-react";
import { Navigate, useParams, useSearchParams } from "react-router";
import { Avatar, fmtTime } from "@/components/avatar";
import {
  canUseProgression,
  formatWorkoutRef,
  historyLimit,
  parseWorkoutRef,
} from "@/features/acesso/policy";
import { CONQUISTAS } from "@/features/conquistas/catalogo";
import { CartaoDoDesafio } from "@/features/desafios/cartao";
import { dadosDoDesafio } from "@/features/desafios/service";
import { DesafiosScreen } from "@/features/desafios/tela";
import { WorkoutEditor } from "@/features/meus-treinos/editor";
import { ComecarPerfil } from "@/features/perfil/comecar";
import { MAX_JUNTO, MIN_JUNTO } from "@/features/sessoes/limits";
import { resolveWorkout } from "@/features/sessoes/service";
import { chainOf, EXERCISES } from "@/features/treino/catalog/catalog";
import {
  buildSteps,
  estimateMinutes,
  SEM_IMPACTO,
  soSeries,
} from "@/features/treino/catalog/workouts";
import { workoutCards } from "@/features/treino/dados";
import { historicoDeSemanas, semanaAtual } from "@/features/treino/engine/habito";
import { pendingSuggestions } from "@/features/treino/engine/progression";
import { recomendar } from "@/features/treino/engine/recomendar";
import { exerciseHistory, newRecords, weeklyReps } from "@/features/treino/engine/stats";
import { ExerciseScreen, LibraryScreen } from "@/features/treino/telas/exercicios";
import { HomeScreen } from "@/features/treino/telas/inicio";
import { JuntoScreen } from "@/features/treino/telas/junto";
import { PlayerLoader } from "@/features/treino/telas/player-loader";
import { ProgressScreen } from "@/features/treino/telas/progresso";
import { SummaryScreen } from "@/features/treino/telas/resumo";
import { WorkoutScreen } from "@/features/treino/telas/treino";
import { TreinosScreen } from "@/features/treino/telas/treinos";
import { FUSO_PADRAO, numeroDoDia } from "@/lib/datas";
import Link from "~/shims/next-link";
import { notFound, redirect } from "~/shims/next-navigation";
import { progressOf } from "~/substitutos/features/familia/repository";
import { customWorkout, MAX_CUSTOM_WORKOUTS } from "~/substitutos/features/meus-treinos/repository";
import {
  achievementsOf,
  jaTreinou,
  sessionById,
  sessionsOf,
  sessoesDoGrupo,
} from "~/substitutos/features/sessoes/repository";
import { Tela, useDados } from "./dados";
import { perfilEscolhido } from "./perfil-escolhido";
import { exigirTreinador, treinador } from "./treinador";

const UUID = /^[0-9a-f-]{36}$/;
const DIA = 86_400_000;

/** A porta: com perfil escolhido vai ao Início, senão à escolha. */
export function Raiz() {
  return <Navigate to={perfilEscolhido() ? "/inicio" : "/perfis"} replace />;
}

export function Inicio() {
  const estado = useDados(async () => {
    const { user, profile, access, family } = await exigirTreinador();
    if (!profile.onboardedAt) redirect(`/perfis/${profile.id}/comecar`);
    const fuso = family?.timezone ?? FUSO_PADRAO;
    const agora = Date.now();
    const [sessions, progress, workouts, desafio] = await Promise.all([
      sessionsOf(user.id, profile.id, { since: new Date(agora - 120 * DIA) }),
      progressOf(user.id, profile.id),
      workoutCards(user.id, access),
      dadosDoDesafio(user.id, profile.id, fuso, access),
    ]);
    const hoje = numeroDoDia(agora, fuso);
    const rec = recomendar({
      candidatos: workouts.map((w) => ({
        ref: w.ref,
        name: w.name,
        focus: w.focus,
        level: w.level,
        minutos: estimateMinutes(w),
        locked: w.locked,
      })),
      recentes: sessions.slice(-5),
      minutosPref: profile.minutesPref,
      intensidade: profile.intensity,
      treinouHoje: sessions.some((s) => numeroDoDia(s.startedAt, fuso) === hoje),
      dia: hoje,
    });
    const card = rec && workouts.find((w) => w.ref === rec.ref);
    const semana = semanaAtual(sessions, agora, fuso, profile.weeklyGoal);
    const historico = historicoDeSemanas(sessions, agora, fuso, profile.weeklyGoal);
    const volume = weeklyReps(sessions, 1, agora, fuso)[0] ?? { reps: 0, minutes: 0 };
    return { profile, card, rec, semana, historico, volume, progress, access, desafio };
  }, []);
  return (
    <Tela estado={estado}>
      {(d) => (
        <HomeScreen
          profile={d.profile}
          hoje={d.card && d.rec ? { card: d.card, motivo: d.rec.motivo } : null}
          semana={{
            ...d.semana,
            seguidas: d.historico.seguidas,
            reps: d.volume.reps,
            minutos: d.volume.minutes,
          }}
          sugestoes={pendingSuggestions(d.progress)}
          progress={d.progress}
          paid={canUseProgression(d.access)}
          desafio={d.desafio.liberado ? <CartaoDoDesafio dados={d.desafio} /> : null}
        />
      )}
    </Tela>
  );
}

export function Comecar() {
  const { id = "" } = useParams();
  const estado = useDados(async () => {
    const { profiles } = await treinador();
    const perfil = profiles.find((p) => p.id === id);
    if (!perfil) notFound();
    return { id: perfil.id, name: perfil.name, color: perfil.color };
  }, [id]);
  return <Tela estado={estado}>{(perfil) => <ComecarPerfil perfil={perfil} />}</Tela>;
}

/** Treino com algum exercício de salto (os que "leve" troca por versão sem impacto). */
const temPulo = (steps: ReturnType<typeof buildSteps>) =>
  steps.some((s) =>
    s.kind === "amrap"
      ? s.circuit.some((c) => c.exerciseId in SEM_IMPACTO)
      : s.kind === "exercise" && s.exerciseId in SEM_IMPACTO,
  );

export function Treinos() {
  const estado = useDados(async () => {
    const { user, profile, access } = await exigirTreinador();
    const cards = await workoutCards(user.id, access);
    return { profile, cards };
  }, []);
  return (
    <Tela estado={estado}>
      {(d) => (
        <TreinosScreen
          profile={d.profile}
          treinos={d.cards.map((w) => ({
            ...w,
            minutos: estimateMinutes(w),
            semPulo: !temPulo(buildSteps(w)),
          }))}
          podeMontar
          maxMeus={MAX_CUSTOM_WORKOUTS}
        />
      )}
    </Tela>
  );
}

export function Treino() {
  const [busca] = useSearchParams();
  const ref = busca.get("ref") ?? "";
  const estado = useDados(async () => {
    const parsed = parseWorkoutRef(ref);
    if (!parsed || parsed.kind === "pratica") notFound();
    const { user, profile, access } = await exigirTreinador();
    const [{ workout }, levels] = await Promise.all([
      resolveWorkout(user.id, access, parsed),
      progressOf(user.id, profile.id),
    ]);
    if (!workout) notFound();
    return { parsed, profile, workout, levels };
  }, [ref]);
  return (
    <Tela estado={estado}>
      {({ parsed, profile, workout, levels }) => (
        <WorkoutScreen
          workout={workout}
          workoutRef={parsed.kind === "meu" ? `meu:${parsed.id}` : `catalogo:${parsed.id}`}
          levels={levels}
          cameraAllowed
          editHref={parsed.kind === "meu" ? `/meus-treinos/${parsed.id}` : undefined}
          perfil={{ name: profile.name, color: profile.color, intensity: profile.intensity }}
        />
      )}
    </Tela>
  );
}

export function Treinar() {
  const [busca] = useSearchParams();
  const chave = busca.toString();
  const estado = useDados(
    async () => {
      const ref = parseWorkoutRef(busca.get("ref") ?? "");
      if (!ref) notFound();
      const { user, profile, access, profiles, group } = await exigirTreinador();
      const pedido = busca.get("modo");
      const mode = pedido === "camera" ? "camera" : "manual";
      const [{ workout, name }, levels, treinou] = await Promise.all([
        resolveWorkout(user.id, access, ref),
        progressOf(user.id, profile.id),
        jaTreinou(user.id, profile.id),
      ]);
      const ids = [...new Set((busca.get("junto") ?? "").split(",").filter(Boolean))];
      const juntos = ids.length ? profiles.filter((p) => ids.includes(p.id) && p.onboardedAt) : [];
      if (
        ids.length &&
        (juntos.length !== ids.length ||
          juntos.length < MIN_JUNTO ||
          juntos.length > MAX_JUNTO ||
          !workout ||
          !soSeries(workout))
      )
        redirect("/junto");
      const grupo = juntos.length
        ? await Promise.all(
            juntos.map(async (p) => ({
              profileId: p.id,
              name: p.name,
              color: p.color,
              levels: await progressOf(user.id, p.id),
              intensidade: p.intensity,
            })),
          )
        : undefined;
      return {
        ref,
        user,
        profile,
        group,
        workout,
        name,
        levels,
        treinou,
        mode,
        ids,
        grupo,
      } as const;
    },
    [chave],
    { congelar: true },
  );
  return (
    <Tela estado={estado}>
      {(d) => (
        <PlayerLoader
          scope={{ actorId: d.user.id, familyGroupId: d.group.id }}
          key={`${d.profile.id}:${formatWorkoutRef(d.ref)}:${d.mode}:${d.ids.join(",")}`}
          profile={{
            id: d.profile.id,
            name: d.profile.name,
            color: d.profile.color,
            intensity: d.profile.intensity,
          }}
          primeiroTreino={!d.treinou}
          workout={d.workout}
          practiceExerciseId={d.ref.kind === "pratica" ? d.ref.exerciseId : null}
          workoutRef={formatWorkoutRef(d.ref)}
          workoutName={d.name}
          mode={d.mode}
          levels={d.levels}
          grupo={d.grupo}
        />
      )}
    </Tela>
  );
}

export function Exercicios() {
  const estado = useDados(async () => {
    const { user, profile } = await exigirTreinador();
    return { profile, progress: await progressOf(user.id, profile.id) };
  }, []);
  return (
    <Tela estado={estado}>
      {(d) => <LibraryScreen profile={d.profile} progress={d.progress} />}
    </Tela>
  );
}

export function Exercicio() {
  const { id = "" } = useParams();
  const estado = useDados(async () => {
    if (!EXERCISES.some((e) => e.id === id)) notFound();
    const { user, profile } = await exigirTreinador();
    const history = exerciseHistory(await sessionsOf(user.id, profile.id), id);
    return { best: history.reduce((m, h) => Math.max(m, h.best), 0) };
  }, [id]);
  return (
    <Tela estado={estado}>
      {(d) => <ExerciseScreen key={id} id={id} best={d.best} cameraAllowed />}
    </Tela>
  );
}

export function Progresso() {
  const estado = useDados(async () => {
    const { user, profile, access, family } = await exigirTreinador();
    const fuso = family?.timezone ?? FUSO_PADRAO;
    const [sessions, progress, earned, desafio] = await Promise.all([
      sessionsOf(user.id, profile.id, { since: new Date(Date.now() - 400 * DIA) }),
      progressOf(user.id, profile.id),
      achievementsOf(user.id, profile.id),
      dadosDoDesafio(user.id, profile.id, fuso, access),
    ]);
    const semanas = historicoDeSemanas(sessions, Date.now(), fuso, profile.weeklyGoal);
    return { profile, access, fuso, sessions, progress, earned, desafio, semanas };
  }, []);
  return (
    <Tela estado={estado}>
      {(d) => (
        <ProgressScreen
          profile={d.profile}
          sessions={d.sessions}
          progress={d.progress}
          achievements={d.earned.map((a) => a.achievementId)}
          allAchievements={CONQUISTAS}
          paid
          historyLimit={historyLimit(d.access)}
          fuso={d.fuso}
          meta={d.profile.weeklyGoal}
          semanas={d.semanas.semanas}
          seguidas={d.semanas.seguidas}
          desafio={<CartaoDoDesafio dados={d.desafio} />}
          seusDados={
            <>
              <div className="section-title">
                <h2>Seus dados</h2>
                <span className="muted">ficam só neste celular</span>
              </div>
              <div className="row">
                <Link className="btn" href="/conta">
                  <Download size={18} /> Fazer backup
                </Link>
              </div>
            </>
          }
        />
      )}
    </Tela>
  );
}

export function Resumo() {
  const { id = "" } = useParams();
  const estado = useDados(async () => {
    if (!UUID.test(id)) notFound();
    const { user, profiles } = await treinador();
    const session = await sessionById(user.id, id);
    if (!session || !profiles.some((p) => p.id === session.profileId)) notFound();
    const [history, progress, earned] = await Promise.all([
      sessionsOf(user.id, session.profileId),
      progressOf(user.id, session.profileId),
      achievementsOf(user.id, session.profileId),
    ]);
    const previous = history.filter((s) => s.startedAt < session.startedAt);
    const chainsInSession = new Set(
      session.logs.flatMap((l) => {
        const chain = chainOf(l.exerciseId);
        return chain ? [chain.id] : [];
      }),
    );
    const isLatest = history.at(-1)?.id === session.id;
    return {
      session,
      profileName: profiles.find((p) => p.id === session.profileId)?.name ?? "",
      records: newRecords(previous, session.logs),
      suggestions: isLatest
        ? pendingSuggestions(progress).filter((s) => chainsInSession.has(s.chainId))
        : [],
      achievements: earned
        .filter((a) => a.sessionId === session.id)
        .flatMap((a) => CONQUISTAS.filter((c) => c.id === a.achievementId)),
    };
  }, [id]);
  return (
    <Tela estado={estado}>
      {(d) => (
        <SummaryScreen
          profileId={d.session.profileId}
          profileName={d.profileName}
          session={d.session}
          records={d.records}
          suggestions={d.suggestions}
          achievements={d.achievements}
          progressionAllowed
        />
      )}
    </Tela>
  );
}

const SENSACAO = { facil: "achou fácil", na_medida: "achou na medida", dificil: "achou difícil" };

/** Resumo de treinar junto: cada pessoa com o seu treino, sem placar entre elas. */
export function ResumoDoGrupo() {
  const { id = "" } = useParams();
  const estado = useDados(async () => {
    if (!UUID.test(id)) notFound();
    const { user, profiles } = await treinador();
    const sessoes = await sessoesDoGrupo(user.id, id);
    if (!sessoes.length) notFound();
    return { profiles, sessoes };
  }, [id]);
  return (
    <Tela estado={estado}>
      {({ profiles, sessoes }) => {
        const primeira = sessoes[0];
        return (
          <div className="screen">
            <main className="scroll narrow" id="conteudo">
              <div className="summary">
                <div className="summary-hero">
                  <span className="muted">{primeira?.workoutName}</span>
                  <h1>Treinaram juntos!</h1>
                  <p className="muted">
                    {fmtTime(primeira?.duration ?? 0)} · cada treino ficou salvo no perfil de cada
                    um
                  </p>
                </div>
                <div className="stack">
                  {sessoes.map((s) => {
                    const p = profiles.find((x) => x.id === s.profileId);
                    const reps = s.logs.reduce((t, l) => t + l.reps, 0);
                    return (
                      <Link key={s.id} href={`/resumo/${s.id}`} className="card suggestion">
                        {p && <Avatar profile={p} size="2.5rem" />}
                        <span className="grow">
                          <strong>{p?.name ?? "Perfil"}</strong>
                          <small className="muted block-line">
                            {s.logs.length} séries · {reps} repetições
                            {s.feeling ? ` · ${SENSACAO[s.feeling]}` : ""}
                          </small>
                        </span>
                        <span className="chip">Ver</span>
                      </Link>
                    );
                  })}
                </div>
                <div className="center-row">
                  <Link href="/perfis" className="btn primary big" data-autofocus>
                    Voltar aos perfis
                  </Link>
                </div>
              </div>
            </main>
          </div>
        );
      }}
    </Tela>
  );
}

export function Desafios() {
  const estado = useDados(async () => {
    const { user, profile, access, family } = await exigirTreinador();
    const dados = await dadosDoDesafio(
      user.id,
      profile.id,
      family?.timezone ?? FUSO_PADRAO,
      access,
    );
    return { profile, dados };
  }, []);
  return (
    <Tela estado={estado}>{(d) => <DesafiosScreen profile={d.profile} dados={d.dados} />}</Tela>
  );
}

export function Junto() {
  const estado = useDados(async () => {
    const { user, profiles, access } = await treinador();
    const perfis = profiles.filter((p) => p.onboardedAt);
    const cards = perfis.length >= MIN_JUNTO ? await workoutCards(user.id, access) : [];
    return { perfis, cards };
  }, []);
  return (
    <Tela estado={estado}>
      {({ perfis, cards }) =>
        perfis.length < MIN_JUNTO ? (
          <main className="profiles" id="conteudo">
            <h1>Treinar junto</h1>
            <p className="muted">
              <Lock size={16} /> Precisa de pelo menos dois perfis prontos. Crie outro em "Quem vai
              treinar?".
            </p>
            <Link href="/perfis" className="btn primary">
              Voltar aos perfis
            </Link>
          </main>
        ) : (
          <JuntoScreen
            perfis={perfis.map(({ id, name, color }) => ({ id, name, color }))}
            treinos={cards
              .filter((w) => !w.locked && soSeries(w))
              .map((w) => ({
                ref: w.ref,
                name: w.name,
                focus: w.focus,
                minutos: estimateMinutes(w),
              }))}
            cameraPermitida
          />
        )
      }
    </Tela>
  );
}

export function EditarTreino() {
  const { id = "" } = useParams();
  const estado = useDados(async () => {
    if (id === "novo") return null;
    if (!UUID.test(id)) notFound();
    const { user } = await exigirTreinador();
    const workout = await customWorkout(user.id, id);
    if (!workout) notFound();
    const { name, subtitle, level, focus, blocks } = workout;
    return { name, subtitle, level, focus, blocks };
  }, [id]);
  return (
    <Tela estado={estado}>
      {(inicial) =>
        inicial ? (
          <WorkoutEditor key={id} id={id} initial={inicial} />
        ) : (
          <WorkoutEditor key="novo" />
        )
      }
    </Tela>
  );
}
