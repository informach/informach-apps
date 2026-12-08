import { deploymentCommit } from "@informach/config/deployment";
export function GET() {
  return Response.json(
    { ok: true, app: "conta", commit: deploymentCommit() },
    { headers: { "Cache-Control": "no-store" } },
  );
}
