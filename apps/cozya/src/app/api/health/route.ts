import { deploymentCommit } from "@informach/config/deployment";
import { NextResponse } from "next/server";

export async function GET() {
  return NextResponse.json({
    status: "ok",
    app: "cozya",
    commit: deploymentCommit(),
    timestamp: new Date().toISOString(),
  });
}
