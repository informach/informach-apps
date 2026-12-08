import { deploymentCommit } from "@informach/config/deployment";
export function GET() {
  return Response.json({
    app: "edi",
    commit: deploymentCommit(),
    time: new Date().toISOString(),
  });
}
