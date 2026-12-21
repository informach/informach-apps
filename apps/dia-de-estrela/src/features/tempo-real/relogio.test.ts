import { describe, expect, it } from "vitest";
import { deveAtualizar, ESPERA_MINIMA_MS, proximaEspera } from "./relogio";

const pais = { intervaloMs: 45_000, intervaloConectadoMs: 2 * 60_000 };
const crianca = { intervaloMs: 60_000, intervaloConectadoMs: 10 * 60_000 };

describe("relógio da tela", () => {
  it("sem tempo real, confere exatamente no prazo medido da última atualização", () => {
    // Conferiu 1 ms depois de atualizar: a próxima espera é o que falta, não um intervalo cheio.
    const estado = { ultima: 1_000, agora: 1_001, conectado: false, visivel: true };
    expect(proximaEspera(pais, estado)).toBe(44_999);
    expect(deveAtualizar(pais, { ...estado, agora: 46_000 })).toBe(true);
    expect(deveAtualizar(pais, { ...estado, agora: 45_999 })).toBe(false);
  });

  it("com tempo real, espera o intervalo longo, mas confere a conexão a cada intervalo curto", () => {
    const estado = { ultima: 0, agora: 0, conectado: true, visivel: true };
    expect(proximaEspera(crianca, estado)).toBe(60_000);
    expect(deveAtualizar(crianca, { ...estado, agora: 9 * 60_000 })).toBe(false);
    expect(deveAtualizar(crianca, { ...estado, agora: 10 * 60_000 })).toBe(true);
    // A conexão caiu 5 minutos depois da última atualização: já passou do prazo curto.
    expect(deveAtualizar(crianca, { ...estado, agora: 5 * 60_000, conectado: false })).toBe(true);
  });

  it("na reta final do prazo conectado, espera só o que falta", () => {
    const estado = { ultima: 0, agora: 9 * 60_000 + 30_000, conectado: true, visivel: true };
    expect(proximaEspera(crianca, estado)).toBe(30_000);
  });

  it("atrasado, confere logo, sem laço apertado", () => {
    const estado = { ultima: 0, agora: 20 * 60_000, conectado: true, visivel: true };
    expect(proximaEspera(crianca, estado)).toBe(ESPERA_MINIMA_MS);
  });

  it("com a aba escondida, não atualiza e só confere de novo no intervalo curto", () => {
    const estado = { ultima: 0, agora: 20 * 60_000, conectado: false, visivel: false };
    expect(deveAtualizar(crianca, estado)).toBe(false);
    expect(proximaEspera(crianca, estado)).toBe(60_000);
  });
});
