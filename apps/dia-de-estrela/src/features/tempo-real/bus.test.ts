import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("@/lib/env", () => ({ env: { NODE_ENV: "test" } }));
vi.mock("@/lib/redis", () => ({ redis: undefined }));

const { avisarFamilia, fluxoDaFamilia } = await import("./bus");

const FAMILIA = "00000000-0000-4000-8000-000000000001";

async function ler(leitor: ReadableStreamDefaultReader<Uint8Array>, vezes: number) {
  const decoder = new TextDecoder();
  let texto = "";
  for (let i = 0; i < vezes; i++) {
    const { value, done } = await leitor.read();
    if (done) break;
    texto += decoder.decode(value);
  }
  return texto;
}

describe("fluxo de avisos da família", () => {
  // Um controle novo por teste: um sinal já cancelado fecharia o fluxo sem conferir nada.
  let controle: AbortController;
  beforeEach(() => {
    controle = new AbortController();
  });
  afterEach(() => controle.abort());

  it("entrega o aviso que chega durante uma conferência de autorização", async () => {
    let liberar: (ok: boolean) => void = () => {};
    let conferencias = 0;
    const authorized = vi.fn(() => {
      conferencias += 1;
      // A primeira conferência (a do "retry" de abertura) fica pendente.
      if (conferencias === 1) return new Promise<boolean>((resolve) => (liberar = resolve));
      return Promise.resolve(true);
    });
    const resposta = fluxoDaFamilia(FAMILIA, controle.signal, authorized);
    const leitor = (resposta.body as ReadableStream<Uint8Array>).getReader();

    await avisarFamilia(FAMILIA, "lembrete");
    liberar(true);

    const texto = await ler(leitor, 2);
    expect(texto).toContain("retry: 5000");
    expect(texto).toContain("data: lembrete");
    // O aviso esperou e passou por uma conferência própria.
    expect(authorized).toHaveBeenCalledTimes(2);
  });

  it("não entrega nada e fecha quando a autorização cai", async () => {
    const negar = vi.fn(async () => false);
    const resposta = fluxoDaFamilia(FAMILIA, controle.signal, negar);
    const leitor = (resposta.body as ReadableStream<Uint8Array>).getReader();
    await avisarFamilia(FAMILIA, "rotina");
    const { done, value } = await leitor.read();
    expect(done).toBe(true);
    expect(value).toBeUndefined();
    expect(negar).toHaveBeenCalled();
  });
});
