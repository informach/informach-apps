import path from "node:path";
import { deploymentCommit, deploymentEnvironment } from "@informach/config/deployment";
import { withSentryConfig } from "@sentry/nextjs/config";
import type { NextConfig } from "next";

const isolatedSuffix = process.env.RECREIO_E2E_RUN_ID;
if (isolatedSuffix && !/^[a-f0-9]{24}$/.test(isolatedSuffix))
  throw new Error("RECREIO_E2E_RUN_ID must be a 24-character hexadecimal identifier");
if (process.env.NODE_ENV === "production" && !process.env.NEXT_SERVER_ACTIONS_ENCRYPTION_KEY)
  throw new Error("NEXT_SERVER_ACTIONS_ENCRYPTION_KEY is required for production builds");
const config: NextConfig = {
  output: "standalone",
  // Identificador estável por versão. A Vercel aceita no máximo 32 caracteres, e
  // o hash do commit tem 40: os 32 primeiros continuam únicos na prática.
  deploymentId: process.env.NEXT_DEPLOYMENT_ID ?? deploymentCommit()?.slice(0, 32) ?? undefined,
  distDir:
    process.env.RECREIO_ISOLATED_TEST === "1"
      ? isolatedSuffix
        ? `.next-isolated-${isolatedSuffix}`
        : ".next-e2e"
      : ".next",
  outputFileTracingRoot: path.resolve(__dirname, "../.."),
  turbopack: { root: path.resolve(__dirname, "../..") },
  transpilePackages: [
    "@informach/auth",
    "@informach/billing",
    "@informach/config",
    "@informach/db",
    "@informach/emails",
    // O cliente do Morada, a simulação e o esquema do manifesto da arte que ele
    // usa: só entram no que `/jogar/morada` baixa, por `import()`
    // (`features/jogar/carregadores.ts`).
    "@informach/jogo-morada",
    "@informach/morada-arte",
    "@informach/morada-sim",
    "@informach/recreio",
    "@informach/ui",
  ],
  // A plataforma expõe ambiente e commit também no build; o cliente do Sentry
  // os recebe daqui, sem variável NEXT_PUBLIC_* criada à mão.
  env: {
    NEXT_PUBLIC_DEPLOYMENT_ENVIRONMENT: deploymentEnvironment(),
    NEXT_PUBLIC_DEPLOYMENT_COMMIT: deploymentCommit() ?? "",
    // Gravado no build: sem `RECREIO_JOGO_DE_TESTE=1`, os carregadores dos
    // clientes (`features/jogar/carregadores.ts`) nem empacotam o jogo de teste.
    RECREIO_CLIENTE_DE_TESTE: process.env.RECREIO_JOGO_DE_TESTE === "1" ? "1" : "",
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
          ...(process.env.NODE_ENV === "production"
            ? [{ key: "Strict-Transport-Security", value: "max-age=31536000; includeSubDomains" }]
            : []),
        ],
      },
    ];
  },
};
export default withSentryConfig(config, {
  org: process.env.SENTRY_ORG,
  project: process.env.SENTRY_PROJECT,
  authToken: process.env.SENTRY_AUTH_TOKEN,
  tunnelRoute: "/monitoring",
  silent: !process.env.CI,
  sourcemaps: {
    disable: !process.env.SENTRY_AUTH_TOKEN,
    deleteSourcemapsAfterUpload: true,
  },
});
