import * as Sentry from "@sentry/nextjs";
import { scrubEvent } from "./lib/telemetry";

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  environment: process.env.NEXT_PUBLIC_DEPLOYMENT_ENVIRONMENT || process.env.NODE_ENV,
  release: process.env.NEXT_PUBLIC_DEPLOYMENT_COMMIT || undefined,
  sendDefaultPii: false,
  tracesSampleRate: 0,
  replaysSessionSampleRate: 0,
  replaysOnErrorSampleRate: 0,
  beforeSend: scrubEvent,
});
export const onRouterTransitionStart = Sentry.captureRouterTransitionStart;
