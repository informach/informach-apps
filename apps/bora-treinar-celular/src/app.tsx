import { useEffect } from "react";
import { BrowserRouter, Navigate, Route, Routes, useLocation } from "react-router";
import { FocusNav } from "@/components/focus-nav";
import { NaoAchou } from "./dados";
import {
  Comecar,
  Desafios,
  EditarTreino,
  Exercicio,
  Exercicios,
  Inicio,
  Junto,
  Progresso,
  Raiz,
  Resumo,
  ResumoDoGrupo,
  Treinar,
  Treino,
  Treinos,
} from "./rotas";
import { Ajustes } from "./rotas/ajustes";
import { Perfis } from "./rotas/perfis";

/** Cada tela nova começa do topo, como numa navegação de página. */
function RolarAoTopo() {
  const { pathname } = useLocation();
  // biome-ignore lint/correctness/useExhaustiveDependencies: rola a cada troca de endereço
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
}

export function App() {
  return (
    <BrowserRouter>
      <a className="skip" href="#conteudo">
        Pular para o conteúdo
      </a>
      <RolarAoTopo />
      <FocusNav />
      <Routes>
        <Route path="/" element={<Raiz />} />
        <Route path="/perfis" element={<Perfis />} />
        <Route path="/perfis/:id/comecar" element={<Comecar />} />
        <Route path="/inicio" element={<Inicio />} />
        <Route path="/treinos" element={<Treinos />} />
        <Route path="/treino" element={<Treino />} />
        <Route path="/treinar" element={<Treinar />} />
        <Route path="/exercicios" element={<Exercicios />} />
        <Route path="/exercicios/:id" element={<Exercicio />} />
        <Route path="/progresso" element={<Progresso />} />
        <Route path="/resumo/grupo/:id" element={<ResumoDoGrupo />} />
        <Route path="/resumo/:id" element={<Resumo />} />
        <Route path="/desafios" element={<Desafios />} />
        <Route path="/junto" element={<Junto />} />
        <Route path="/meus-treinos" element={<Navigate to="/treinos#meus" replace />} />
        <Route path="/meus-treinos/:id" element={<EditarTreino />} />
        <Route path="/conta" element={<Ajustes />} />
        <Route path="*" element={<NaoAchou />} />
      </Routes>
    </BrowserRouter>
  );
}
