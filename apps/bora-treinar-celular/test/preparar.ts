import { beforeEach } from "vitest";
import { abrirBanco } from "~/banco/banco";
import { motorEmMemoria } from "~/banco/memoria";

// o perfil escolhido fica no localStorage, que o Node dos testes não tem
const guardado = new Map<string, string>();
Object.defineProperty(globalThis, "localStorage", {
  configurable: true,
  value: {
    getItem: (k: string) => guardado.get(k) ?? null,
    setItem: (k: string, v: string) => void guardado.set(k, v),
    removeItem: (k: string) => void guardado.delete(k),
    clear: () => guardado.clear(),
  },
});

beforeEach(async () => {
  guardado.clear();
  await abrirBanco(motorEmMemoria());
});
