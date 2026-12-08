import { deploymentCommit } from "@informach/config/deployment";
import { NextResponse } from "next/server";

export async function GET() {
  return NextResponse.json({
    status: "ok",
    app: "agenda-da-turma",
    commit: deploymentCommit(),
    timestamp: new Date().toISOString(),
  });
}
