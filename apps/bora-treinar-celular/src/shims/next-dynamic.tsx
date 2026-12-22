import { type ComponentType, lazy, type ReactNode, Suspense } from "react";

type Carregado<P> = ComponentType<P> | { default: ComponentType<P> };

/** O `next/dynamic` com `React.lazy`: o pacote do player só baixa quando o treino abre. */
export default function dynamic<P extends object>(
  carregar: () => Promise<Carregado<P>>,
  opcoes: { ssr?: boolean; loading?: () => ReactNode } = {},
): ComponentType<P> {
  const Preguicoso = lazy(async () => {
    const m = await carregar();
    return { default: "default" in m ? m.default : m };
  });
  const Carregando = opcoes.loading;
  const Componente = Preguicoso as unknown as ComponentType<P>;
  return function Dinamico(props: P) {
    return (
      <Suspense fallback={Carregando ? <Carregando /> : null}>
        <Componente {...props} />
      </Suspense>
    );
  };
}
