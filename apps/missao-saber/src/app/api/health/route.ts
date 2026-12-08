import { deploymentCommit, deploymentId } from "@informach/config/deployment";
export function GET() {
  return Response.json({
    app: "missao-saber",
    status: "ok",
    deployment: deploymentId(),
    commit: deploymentCommit(),
  });
}
