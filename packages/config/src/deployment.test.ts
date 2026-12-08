import { describe, expect, it } from "vitest";
import {
  deploymentCommit,
  deploymentEnvironment,
  deploymentId,
  isHostedDeployment,
} from "./deployment";

describe("deployment", () => {
  it("lê os fatos da Vercel", () => {
    const env = {
      VERCEL: "1",
      VERCEL_ENV: "production",
      VERCEL_GIT_COMMIT_SHA: "abc123",
      VERCEL_DEPLOYMENT_ID: "dpl_1",
      NODE_ENV: "production",
    };
    expect(deploymentCommit(env)).toBe("abc123");
    expect(deploymentId(env)).toBe("dpl_1");
    expect(deploymentEnvironment(env)).toBe("production");
    expect(isHostedDeployment(env)).toBe(true);
  });

  it("aceita o Railway enquanto a virada não termina", () => {
    const env = {
      RAILWAY_ENVIRONMENT_ID: "env",
      RAILWAY_ENVIRONMENT_NAME: "production",
      RAILWAY_GIT_COMMIT_SHA: "def456",
      RAILWAY_DEPLOYMENT_ID: "dep",
    };
    expect(deploymentCommit(env)).toBe("def456");
    expect(deploymentId(env)).toBe("dep");
    expect(deploymentEnvironment(env)).toBe("production");
    expect(isHostedDeployment(env)).toBe(true);
  });

  it("fora de plataforma não inventa commit nem hospedagem", () => {
    const env = { NODE_ENV: "development", VERCEL_GIT_COMMIT_SHA: "" };
    expect(deploymentCommit(env)).toBeNull();
    expect(deploymentId(env)).toBeNull();
    expect(deploymentEnvironment(env)).toBe("development");
    expect(isHostedDeployment(env)).toBe(false);
    expect(deploymentEnvironment({})).toBe("development");
  });
});
