"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

/**
 * Com a conexão de tempo real de pé, a tela só se atualiza sozinha nesse
 * intervalo, para a virada do dia e um aviso perdido na reconexão.
 */
const INTERVALO_CONECTADO_MS = 10 * 60_000;

/**
 * Mantém a tela em dia com o resto da família: quando o tablet ou o celular
 * muda algo, o servidor avisa (SSE) e a tela busca de novo o que é dela. Sem
 * conexão de tempo real, atualiza sozinha a cada `intervaloMs`.
 *
 * Cada atualização renderiza a página no servidor. O tablet fica com a tela
 * acesa o dia inteiro, então atualizar a cada minuto com o SSE funcionando
 * gastava a cota de CPU da Vercel Hobby à toa.
 */
export function TempoReal({
  intervaloMs = 60_000,
  aoMudar,
}: {
  intervaloMs?: number;
  aoMudar?: (mudanca: string) => void;
}) {
  const router = useRouter();
  useEffect(() => {
    let espera: ReturnType<typeof setTimeout> | undefined;
    let ultima = Date.now();
    const refrescar = () => {
      ultima = Date.now();
      router.refresh();
    };
    const atualizar = (mudanca: string) => {
      clearTimeout(espera);
      // Junta rajadas (vários toques em seguida) numa atualização só.
      espera = setTimeout(() => {
        aoMudar?.(mudanca);
        refrescar();
      }, 250);
    };
    const fonte = typeof EventSource !== "undefined" ? new EventSource("/api/eventos") : null;
    fonte?.addEventListener("message", (e) => atualizar(String(e.data)));
    const conectado = () => fonte?.readyState === EventSource.OPEN;
    const relogio = setInterval(() => {
      if (document.visibilityState !== "visible") return;
      const intervalo = conectado() ? INTERVALO_CONECTADO_MS : intervaloMs;
      if (Date.now() - ultima >= intervalo) refrescar();
    }, intervaloMs);
    const voltou = () => {
      if (document.visibilityState === "visible") refrescar();
    };
    document.addEventListener("visibilitychange", voltou);
    return () => {
      clearTimeout(espera);
      clearInterval(relogio);
      fonte?.close();
      document.removeEventListener("visibilitychange", voltou);
    };
  }, [router, intervaloMs, aoMudar]);
  return null;
}
