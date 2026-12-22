import { defineConfig } from "vitest/config";
import { aliases, plugins } from "./vite.config.ts";

export default defineConfig({
  plugins,
  oxc: { jsx: { runtime: "automatic" } },
  resolve: { alias: aliases },
  test: {
    // os testes do motor do treino do app web rodam aqui também: provam que o código reaproveitado
    // funciona com os substitutos
    include: ["test/**/*.test.ts", "../bora-treinar/src/features/treino/**/*.test.ts"],
    setupFiles: ["test/preparar.ts"],
    environment: "node",
  },
});
