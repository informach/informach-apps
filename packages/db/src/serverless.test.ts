import { afterEach, describe, expect, it, vi } from "vitest";

const waitUntil = vi.fn();
vi.mock("@vercel/functions", () => ({ waitUntil }));

const { keepAliveUntilIdle, serverlessPoolOptions, SERVERLESS_IDLE_SECONDS } = await import(
  "./serverless"
);

afterEach(() => {
  vi.useRealTimers();
  waitUntil.mockReset();
});

describe("pool na Vercel", () => {
  it("só muda o pool na Vercel: conexões ociosas curtas e a função acordada até fecharem", () => {
    expect(serverlessPoolOptions({})).toEqual({});
    const options = serverlessPoolOptions({ VERCEL: "1" });
    expect(options).toMatchObject({ idle_timeout: SERVERLESS_IDLE_SECONDS, connect_timeout: 30 });
    expect(options.debug).toBe(keepAliveUntilIdle);
  });

  it("segura a requisição até depois do fechamento das conexões ociosas, sem empilhar esperas", async () => {
    vi.useFakeTimers();
    keepAliveUntilIdle();
    const first = waitUntil.mock.calls[0]?.[0] as Promise<void>;
    let firstDone = false;
    void first.then(() => {
      firstDone = true;
    });
    // Uma consulta nova reinicia a espera e libera a anterior na hora.
    keepAliveUntilIdle();
    await Promise.resolve();
    expect(firstDone).toBe(true);
    const second = waitUntil.mock.calls[1]?.[0] as Promise<void>;
    let secondDone = false;
    void second.then(() => {
      secondDone = true;
    });
    await vi.advanceTimersByTimeAsync(SERVERLESS_IDLE_SECONDS * 1_000);
    expect(secondDone).toBe(false);
    await vi.advanceTimersByTimeAsync(1_500);
    expect(secondDone).toBe(true);
  });

  it("fora de uma requisição da Vercel não quebra", () => {
    waitUntil.mockImplementation(() => {
      throw new Error("sem contexto");
    });
    expect(() => keepAliveUntilIdle()).not.toThrow();
  });
});
