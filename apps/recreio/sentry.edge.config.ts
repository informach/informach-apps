import { deploymentCommit, deploymentEnvironment } from "@informach/config/deployment";
import * as Sentry from "@sentry/nextjs";
import { scrubEvent } from "./src/lib/telemetry";

Sentry.init({
  dsn: process.env.SENTRY_DSN,
  environment: deploymentEnvironment(),
  release: deploymentCommit() ?? undefined,
  sendDefaultPii: false,
  tracesSampleRate: 0,
  beforeSend: scrubEvent,
});
