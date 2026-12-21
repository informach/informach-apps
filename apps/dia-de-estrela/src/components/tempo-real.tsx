"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { deveAtualizar, proximaEspera } from "@/features/tempo-real/relogio";

/**
 * Mantém a tela em dia com o resto da família: quando o tablet ou o celular
 * muda algo, o servidor avisa (SSE) e a tela busca de novo o que é dela. Sem
 * conexão de tempo real, atualiza sozinha a cada `intervaloMs`; com ela, só a
 * cada `intervaloConectadoMs`, para o que muda com a hora.
 *
 * Cada atualização renderiza a página no servidor. O tablet fica com a tela
 * acesa o dia inteiro, então atualizar a cada minuto com o SSE funcionando
 * gastava a cota de CPU da Vercel Hobby à toa.
 */
export function TempoReal({
  intervaloMs = 60_000,
  intervaloConectadoMs = 10 * 60_000,
  aoMudar,
}: {
  intervaloMs?: number;
  intervaloConectadoMs?: number;
  aoMudar?: (mudanca: string) => void;
}) {
  const router = useRouter();
  useEffect(() => {
    const relogio = { intervaloMs, intervaloConectadoMs };
    let espera: ReturnType<typeof setTimeout> | undefined;
    let proxima: ReturnType<typeof setTimeout> | undefined;
    let ultima = Date.now();
    const fonte = typeof EventSource !== "undefined" ? new EventSource("/api/eventos") : null;
    const estado = () => ({
      ultima,
      agora: Date.now(),
      conectado: fonte !== null && fonte.readyState === EventSource.OPEN,
      visivel: document.visibilityState === "visible",
    });
    const refrescar = () => {
      ultima = Date.now();
      router.refresh();
    };
    const agendar = () => {
      clearTimeout(proxima);
      proxima = setTimeout(
        () => {
          if (deveAtualizar(relogio, estado())) refrescar();
          agendar();
        },
        proximaEspera(relogio, estado()),
      );
    };
    const atualizar = (mudanca: string) => {
      clearTimeout(espera);
      // Junta rajadas (vários toques em seguida) numa atualização só.
      espera = setTimeout(() => {
        aoMudar?.(mudanca);
        refrescar();
        agendar();
      }, 250);
    };
    fonte?.addEventListener("message", (e) => atualizar(String(e.data)));
    const voltou = () => {
      if (document.visibilityState !== "visible") return;
      refrescar();
      agendar();
    };
    document.addEventListener("visibilitychange", voltou);
    agendar();
    return () => {
      clearTimeout(espera);
      clearTimeout(proxima);
      fonte?.close();
      document.removeEventListener("visibilitychange", voltou);
    };
  }, [router, intervaloMs, intervaloConectadoMs, aoMudar]);
  return null;
}
