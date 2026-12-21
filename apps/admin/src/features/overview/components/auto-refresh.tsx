"use client";
import { useRouter } from "next/navigation";
import { useEffect } from "react";

/**
 * Pede ao servidor os números de novo a cada 5 minutos, só com a aba visível.
 * Cada atualização confere todos os apps (`probeAll`) e acorda cada um deles:
 * a cada minuto, uma aba esquecida aberta gastava a cota de CPU da Vercel Hobby.
 */
export function AutoRefresh({ everyMs = 5 * 60_000 }: { everyMs?: number }) {
  const router = useRouter();
  useEffect(() => {
    const tick = () => {
      if (document.visibilityState === "visible") router.refresh();
    };
    const timer = window.setInterval(tick, everyMs);
    return () => window.clearInterval(timer);
  }, [router, everyMs]);
  return null;
}
