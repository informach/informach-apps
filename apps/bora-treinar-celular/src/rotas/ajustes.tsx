import { ArrowLeft } from "lucide-react";
import { useRef, useState } from "react";
import { useConfirmar } from "@/components/confirmar";
import { FUSO_PADRAO, FUSOS_DO_BRASIL } from "@/lib/datas";
import { useServerAction } from "@/lib/use-server-action";
import { executarAcao } from "~/acao";
import { gerarBackup, juntarBackup } from "~/backup";
import { Tela, useDados } from "~/dados";
import { entregarArquivo } from "~/nativo/arquivo";
import { agendarLembretes } from "~/nativo/lembretes";
import Link from "~/shims/next-link";
import { preferencesAction } from "~/substitutos/features/familia/actions";
import { getFamily } from "~/substitutos/features/familia/repository";

const DIAS = ["D", "S", "T", "Q", "Q", "S", "S"];
const NOMES_DOS_DIAS = ["domingo", "segunda", "terça", "quarta", "quinta", "sexta", "sábado"];
const HORAS = Array.from({ length: 17 }, (_, i) => i + 6);

/** O lugar da "Conta" do app web: lembretes, fuso e backup. */
export function Ajustes() {
  const estado = useDados(async () => {
    const f = await getFamily();
    return {
      reminderDays: f?.reminderDays ?? 0,
      reminderHour: f?.reminderHour ?? 18,
      timezone: f?.timezone ?? FUSO_PADRAO,
    };
  }, []);
  return (
    <div className="screen">
      <header className="topbar">
        <Link href="/perfis" className="icon-btn" aria-label="Voltar aos perfis">
          <ArrowLeft size={20} />
        </Link>
        <h1 className="page-title">Ajustes</h1>
      </header>
      <main className="scroll narrow" id="conteudo">
        <Tela estado={estado}>{(f) => <Lembretes {...f} />}</Tela>
        <div className="section-title">
          <h2>Backup</h2>
        </div>
        <Backup />
        <p className="muted spaced small">
          Bora Treinar no celular. Tudo fica guardado só neste aparelho, sem conta e sem internet.
        </p>
      </main>
    </div>
  );
}

function Lembretes(props: { reminderDays: number; reminderHour: number; timezone: string }) {
  const [dias, setDias] = useState(props.reminderDays);
  const [hora, setHora] = useState(props.reminderHour);
  const [fuso, setFuso] = useState(props.timezone);
  const fusos = FUSOS_DO_BRASIL.some((f) => f.id === props.timezone)
    ? FUSOS_DO_BRASIL
    : [...FUSOS_DO_BRASIL, { id: props.timezone, nome: props.timezone }];
  const [mensagem, setMensagem] = useState("");
  const [pending, start] = useServerAction();
  const salvar = () =>
    start(async () => {
      const r = await preferencesAction({ reminderDays: dias, reminderHour: hora, timezone: fuso });
      if (!r.ok) return setMensagem(r.error);
      const permitido = await agendarLembretes(dias, hora).catch(() => false);
      setMensagem(
        permitido
          ? dias
            ? "Lembretes marcados."
            : "Lembretes desligados."
          : "Salvo, mas o celular não deixou o app mostrar notificações. Libere nas configurações do Android.",
      );
    });
  return (
    <div className="card">
      <strong>Lembrete de treino</strong>
      <p className="muted spaced">Uma notificação neste celular nos dias e na hora escolhidos.</p>
      <fieldset className="row spaced" aria-label="Dias do lembrete">
        {DIAS.map((d, i) => {
          const on = (dias & (1 << i)) !== 0;
          return (
            <button
              type="button"
              key={NOMES_DOS_DIAS[i]}
              className="chip"
              aria-pressed={on}
              aria-label={NOMES_DOS_DIAS[i]}
              onClick={() => setDias(dias ^ (1 << i))}
            >
              {d}
            </button>
          );
        })}
      </fieldset>
      <label className="spaced block">
        <span className="muted">Horário</span>
        <select
          className="field compact"
          value={hora}
          onChange={(e) => setHora(Number(e.target.value))}
        >
          {HORAS.map((h) => (
            <option key={h} value={h}>
              {String(h).padStart(2, "0")}:00
            </option>
          ))}
        </select>
      </label>
      <label className="spaced block">
        <span className="muted">Fuso da família</span>
        <select className="field compact" value={fuso} onChange={(e) => setFuso(e.target.value)}>
          {fusos.map((f) => (
            <option key={f.id} value={f.id}>
              {f.nome}
            </option>
          ))}
        </select>
      </label>
      <div className="row spaced">
        <button type="button" className="btn primary" disabled={pending} onClick={salvar}>
          Salvar
        </button>
      </div>
      <p role="status" className="form-message">
        {mensagem}
      </p>
    </div>
  );
}

function Backup() {
  const [mensagem, setMensagem] = useState("");
  const [pending, start] = useServerAction();
  const [dialogo, confirmar] = useConfirmar();
  const entrada = useRef<HTMLInputElement>(null);

  const salvar = () =>
    start(async () => {
      setMensagem("");
      try {
        const backup = await gerarBackup();
        const dia = new Date().toISOString().slice(0, 10);
        await entregarArquivo(
          `bora-treinar-backup-${dia}.json`,
          JSON.stringify(backup),
          "Backup do Bora Treinar",
        );
      } catch (erro) {
        // fechar a folha de compartilhar sem escolher também cai aqui
        if (!String(erro).toLowerCase().includes("cancel"))
          setMensagem("Não foi possível gerar o backup. Tente de novo.");
      }
    });

  const juntar = async (arquivo: File) => {
    const sim = await confirmar({
      titulo: "Juntar este backup?",
      texto:
        "Os perfis e treinos do arquivo entram neste celular. Nada daqui é apagado; nos níveis fica o mais recente.",
      confirmar: "Juntar",
    });
    if (!sim) return;
    start(async () => {
      const texto = await arquivo.text();
      const r = await executarAcao(() => juntarBackup(texto));
      setMensagem(
        r.ok
          ? `Pronto: ${r.data.perfis} perfil(is) e ${r.data.treinos} treino(s) novos neste celular.`
          : r.error,
      );
    });
  };

  return (
    <div className="card">
      {dialogo}
      <strong>Guardar e juntar</strong>
      <p className="muted spaced">
        O backup é um arquivo com os perfis, os treinos, os níveis e as conquistas. Guarde no Drive,
        mande por mensagem ou passe para o outro celular da casa e use "Juntar um backup" lá.
      </p>
      <div className="row spaced">
        <button type="button" className="btn primary" disabled={pending} onClick={salvar}>
          Salvar backup
        </button>
        <button
          type="button"
          className="btn ghost"
          disabled={pending}
          onClick={() => entrada.current?.click()}
        >
          Juntar um backup
        </button>
        <input
          ref={entrada}
          type="file"
          accept="application/json,.json"
          hidden
          onChange={(e) => {
            const arquivo = e.target.files?.[0];
            e.target.value = "";
            if (arquivo) void juntar(arquivo);
          }}
        />
      </div>
      <p role="status" className="form-message">
        {mensagem}
      </p>
    </div>
  );
}
