import { Pencil, Plus, Settings, Users } from "lucide-react";
import { useState } from "react";
import { useNavigate } from "react-router";
import { Avatar } from "@/components/avatar";
import { useConfirmar } from "@/components/confirmar";
import { CamposDoTreino, type JeitoDeTreinar } from "@/features/perfil/campos";
import { ritmoDaIntensidade } from "@/features/perfil/regras";
import { semanaAtual } from "@/features/treino/engine/habito";
import { unlockAudio } from "@/features/treino/engine/voice";
import { FUSO_PADRAO, inicioDaSemana, inicioDoDiaLocal, numeroDoDia } from "@/lib/datas";
import { useServerAction } from "@/lib/use-server-action";
import { Tela, useDados } from "~/dados";
import { CORES_DOS_PERFIS, LIMITE_DE_PERFIS } from "~/local";
import Link from "~/shims/next-link";
import {
  criarPerfilAction,
  deleteProfileAction,
  editarPerfilAction,
  selectProfileAction,
} from "~/substitutos/features/familia/actions";
import { volumeDaFamiliaDesde } from "~/substitutos/features/sessoes/repository";
import { treinador } from "~/treinador";

type Perfil = {
  id: string;
  name: string;
  color: string;
  pronto: boolean;
  jeito: JeitoDeTreinar;
  status: string;
};

async function carregar(): Promise<Perfil[]> {
  const { user, profiles, family, group } = await treinador();
  const fuso = family?.timezone ?? FUSO_PADRAO;
  const agora = Date.now();
  const semana = await volumeDaFamiliaDesde(
    user.id,
    group.id,
    inicioDoDiaLocal(inicioDaSemana(agora, fuso), fuso),
  );
  const hoje = numeroDoDia(agora, fuso);
  return profiles.map((p) => {
    const minhas = semana.filter((s) => s.profileId === p.id);
    const s = semanaAtual(minhas, agora, fuso, p.weeklyGoal);
    const treinouHoje = minhas.some((x) => numeroDoDia(x.startedAt, fuso) === hoje);
    return {
      id: p.id,
      name: p.name,
      color: p.color,
      pronto: !!p.onboardedAt,
      jeito: { ritmo: ritmoDaIntensidade(p.intensity), minutos: p.minutesPref, dias: p.weeklyGoal },
      status: s.cumprida
        ? "Semana cumprida"
        : treinouHoje
          ? `Treinou hoje · ${s.dias} de ${s.meta}`
          : `${s.dias} de ${s.meta} dias nesta semana`,
    };
  });
}

export function Perfis() {
  const estado = useDados(carregar, []);
  return <Tela estado={estado}>{(perfis) => <PortaDosPerfis perfis={perfis} />}</Tela>;
}

function EscolherCor({ cor, aoMudar }: { cor: string; aoMudar: (c: string) => void }) {
  return (
    <fieldset className="cores">
      <legend className="muted small">Cor</legend>
      <div className="row">
        {CORES_DOS_PERFIS.map((c) => (
          <button
            key={c}
            type="button"
            className="cor"
            style={{ background: c }}
            aria-label={`Cor ${c}`}
            aria-pressed={c === cor}
            onClick={() => aoMudar(c)}
          />
        ))}
      </div>
    </fieldset>
  );
}

/**
 * "Quem vai treinar?": a mesma porta do app web, com o perfil criado aqui mesmo (nome e cor), sem
 * a central de pessoas.
 */
function PortaDosPerfis({ perfis }: { perfis: Perfil[] }) {
  const navigate = useNavigate();
  const [criando, setCriando] = useState(false);
  const [gerenciando, setGerenciando] = useState(false);
  const [editando, setEditando] = useState<Perfil | null>(null);
  const [nome, setNome] = useState("");
  const [cor, setCor] = useState(
    CORES_DOS_PERFIS[perfis.length % CORES_DOS_PERFIS.length] ?? "#3D7BFF",
  );
  const [jeito, setJeito] = useState<JeitoDeTreinar>({ ritmo: "comecando", minutos: 20, dias: 3 });
  const [mensagem, setMensagem] = useState("");
  const [pending, start] = useServerAction();
  const [dialogo, confirmar] = useConfirmar();
  const mostrarFormulario = criando || perfis.length === 0;
  const cheio = perfis.length >= LIMITE_DE_PERFIS;

  const entrar = (p: Perfil) =>
    start(async () => {
      unlockAudio();
      const r = await selectProfileAction(p.id);
      if (!r.ok) return setMensagem(r.error);
      void navigate(p.pronto ? "/inicio" : `/perfis/${p.id}/comecar`);
    });

  const criar = () =>
    start(async () => {
      unlockAudio();
      const r = await criarPerfilAction({ nome, cor });
      if (!r.ok) return setMensagem(r.error);
      setNome("");
      setCriando(false);
      void navigate(`/perfis/${r.data.id}/comecar`);
    });

  const abrirEdicao = (p: Perfil) => {
    setEditando(p);
    setNome(p.name);
    setCor(p.color);
    setJeito(p.jeito);
    setMensagem("");
  };

  const salvarEdicao = () =>
    start(async () => {
      if (!editando) return;
      const r = await editarPerfilAction(editando.id, { nome, cor }, jeito);
      if (!r.ok) return setMensagem(r.error);
      setEditando(null);
      setNome("");
    });

  const apagar = async (p: Perfil) => {
    const sim = await confirmar({
      titulo: `Apagar o perfil ${p.name}?`,
      texto: "O histórico de treinos, os níveis e as conquistas desse perfil saem junto.",
      confirmar: "Apagar perfil",
      perigo: true,
    });
    if (!sim) return;
    start(async () => {
      const r = await deleteProfileAction(p.id);
      setMensagem(r.ok ? "" : r.error);
      setEditando(null);
      setNome("");
    });
  };

  if (editando)
    return (
      <main className="profiles" id="conteudo">
        {dialogo}
        <h1>Editar {editando.name}</h1>
        <form
          className="new-profile"
          onSubmit={(e) => {
            e.preventDefault();
            salvarEdicao();
          }}
        >
          <Avatar profile={{ name: nome || editando.name, color: cor }} size="7rem" />
          <label>
            Nome
            <input
              className="field"
              value={nome}
              maxLength={30}
              onChange={(e) => setNome(e.target.value)}
              required
            />
          </label>
          <EscolherCor cor={cor} aoMudar={setCor} />
          <CamposDoTreino valor={jeito} aoMudar={setJeito} nome={nome || editando.name} />
          <p className="muted small">
            Mudar o jeito de treinar não mexe nos níveis que já foram conquistados.
          </p>
          <div className="row">
            <button
              type="button"
              className="btn ghost"
              onClick={() => {
                setEditando(null);
                setNome("");
              }}
            >
              Cancelar
            </button>
            <button type="submit" className="btn primary" disabled={pending || !nome.trim()}>
              Salvar
            </button>
          </div>
          <button type="button" className="btn ghost perigo" onClick={() => apagar(editando)}>
            Apagar perfil
          </button>
          <p role="status" className="form-message">
            {mensagem}
          </p>
        </form>
      </main>
    );

  if (mostrarFormulario)
    return (
      <main className="profiles" id="conteudo">
        <div className="brand">
          <i />
          Bora Treinar
        </div>
        <h1>{perfis.length ? "Novo perfil" : "Quem vai treinar?"}</h1>
        <form
          className="new-profile"
          onSubmit={(e) => {
            e.preventDefault();
            criar();
          }}
        >
          <Avatar profile={{ name: nome || "?", color: cor }} size="7rem" />
          <label>
            Nome
            <input
              className="field"
              value={nome}
              maxLength={30}
              placeholder="Como chamar quem vai treinar"
              onChange={(e) => setNome(e.target.value)}
              required
            />
          </label>
          <EscolherCor cor={cor} aoMudar={setCor} />
          <div className="row">
            {perfis.length > 0 && (
              <button type="button" className="btn ghost" onClick={() => setCriando(false)}>
                Cancelar
              </button>
            )}
            <button type="submit" className="btn primary" disabled={!nome.trim() || pending}>
              Criar perfil
            </button>
          </div>
          {perfis.length === 0 && (
            <Link href="/conta" className="btn ghost">
              Trazer perfis de um backup
            </Link>
          )}
          <p role="status" className="form-message">
            {mensagem}
          </p>
        </form>
      </main>
    );

  return (
    <main className="profiles" id="conteudo">
      {dialogo}
      <div className="brand">
        <i />
        Bora Treinar
      </div>
      <h1>{gerenciando ? "Gerenciar perfis" : "Quem vai treinar?"}</h1>
      <div className="profile-row">
        {perfis.map((p, i) => (
          <button
            type="button"
            key={p.id}
            className="profile-tile"
            data-autofocus={i === 0 ? true : undefined}
            disabled={pending}
            onClick={() => (gerenciando ? abrirEdicao(p) : entrar(p))}
          >
            <Avatar profile={p} />
            {gerenciando && (
              <span className="icon-btn remove" aria-hidden>
                <Pencil size={16} />
              </span>
            )}
            <strong>{p.name}</strong>
            {!gerenciando && (
              <span className="muted small perfil-status">{p.pronto ? p.status : "Novo"}</span>
            )}
          </button>
        ))}
        {!gerenciando && !cheio && (
          <button type="button" className="profile-tile" onClick={() => setCriando(true)}>
            <span className="avatar add">
              <Plus size={40} />
            </span>
            <span className="muted">
              Adicionar · {perfis.length} de {LIMITE_DE_PERFIS}
            </span>
          </button>
        )}
      </div>
      <div className="row">
        <button type="button" className="btn ghost" onClick={() => setGerenciando(!gerenciando)}>
          {gerenciando ? "Pronto" : "Gerenciar perfis"}
        </button>
        {!gerenciando && perfis.filter((p) => p.pronto).length >= 2 && (
          <Link href="/junto" className="btn ghost">
            <Users size={18} /> Treinar junto
          </Link>
        )}
        <Link href="/conta" className="btn ghost">
          <Settings size={18} /> Ajustes e backup
        </Link>
      </div>
      <p role="status" className="form-message">
        {mensagem}
      </p>
    </main>
  );
}
