import { deploymentCommit, deploymentId } from "@informach/config/deployment";
export function GET() {
  return Response.json({
    app: "bora-treinar",
    status: "ok",
    deployment: deploymentId(),
    commit: deploymentCommit(),
  });
}
