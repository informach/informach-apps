import { type ReactNode, useEffect, useState, useSyncExternalStore } from "react";
import { useNavigate } from "react-router";
import { aoMudar } from "~/banco/banco";
import { NaoEncontrado, Redirecionar } from "~/shims/next-navigation";

let versao = 0;
const ouvir = (avisar: () => void) =>
  aoMudar(() => {
    versao += 1;
    avisar();
  });
const versaoAtual = () => versao;

type Estado<T> =
  | { tipo: "carregando" }
  | { tipo: "pronto"; valor: T }
  | { tipo: "sumiu" }
  | { tipo: "erro"; mensagem: string };

/**
 * O papel das páginas do servidor: carrega os dados da tela no banco do aparelho e recarrega
 * depois de cada gravação. Um `redirect()` ou `notFound()` dentro do carregamento funciona como
 * no Next. Com `congelar`, carrega uma vez só (o player não pode ser remontado no meio do treino).
 */
export function useDados<T>(
  carregar: () => Promise<T>,
  chave: readonly unknown[],
  { congelar = false } = {},
): Estado<T> {
  const v = useSyncExternalStore(ouvir, versaoAtual);
  const navigate = useNavigate();
  const [estado, setEstado] = useState<Estado<T>>({ tipo: "carregando" });
  // biome-ignore lint/correctness/useExhaustiveDependencies: a chave é quem diz quando recarregar
  useEffect(() => {
    let vivo = true;
    carregar().then(
      (valor) => vivo && setEstado({ tipo: "pronto", valor }),
      (erro: unknown) => {
        if (!vivo) return;
        if (erro instanceof Redirecionar) void navigate(erro.destino, { replace: true });
        else if (erro instanceof NaoEncontrado) setEstado({ tipo: "sumiu" });
        else {
          console.error(erro);
          setEstado({
            tipo: "erro",
            mensagem: erro instanceof Error ? erro.message : "Algo deu errado ao abrir a tela.",
          });
        }
      },
    );
    return () => {
      vivo = false;
    };
  }, [congelar ? 0 : v, ...chave]);
  return estado;
}

export function Tela<T>({
  estado,
  children,
}: {
  estado: Estado<T>;
  children: (v: T) => ReactNode;
}) {
  if (estado.tipo === "carregando") return <main className="profiles" id="conteudo" aria-busy />;
  if (estado.tipo === "sumiu") return <NaoAchou />;
  if (estado.tipo === "erro")
    return (
      <main className="profiles" id="conteudo">
        <h1>Algo deu errado</h1>
        <p className="muted">{estado.mensagem}</p>
        <button type="button" className="btn primary" onClick={() => window.location.reload()}>
          Tentar de novo
        </button>
      </main>
    );
  return <>{children(estado.valor)}</>;
}

export function NaoAchou() {
  const navigate = useNavigate();
  return (
    <main className="profiles" id="conteudo">
      <h1>Não achamos esta tela</h1>
      <button type="button" className="btn primary" onClick={() => void navigate("/perfis")}>
        Voltar aos perfis
      </button>
    </main>
  );
}
