import { deploymentCommit, deploymentId } from "@informach/config/deployment";
export function GET() {
  return Response.json({
    app: "dia-de-estrela",
    status: "ok",
    deployment: deploymentId(),
    commit: deploymentCommit(),
  });
}
