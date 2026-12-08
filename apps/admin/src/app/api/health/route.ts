import { deploymentCommit } from "@informach/config/deployment";
/** Não toca o banco de propósito: responde qual versão está servindo mesmo num deploy ruim. */
export function GET() {
  return Response.json(
    {
      app: "admin",
      commit: deploymentCommit(),
      time: new Date().toISOString(),
    },
    { headers: { "Cache-Control": "no-store" } },
  );
}
