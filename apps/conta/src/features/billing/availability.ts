import { SALES_PAUSED } from "@informach/config/sales";

type BillingConfiguration = {
  COMPASSO_BILLING_ENABLED: boolean;
  STRIPE_SECRET_KEY: string;
  STRIPE_PORTAL_CONFIGURATION_ID: string;
};

/**
 * Admission of new charges is distinct from servicing an existing contract.
 * `SALES_PAUSED` (`@informach/config/sales`) closes every new commitment across
 * the products, on top of the per-deployment `COMPASSO_BILLING_ENABLED`.
 */
export function billingAvailability(
  env: BillingConfiguration,
  activeParticipation: boolean,
  salesPaused: boolean = SALES_PAUSED,
) {
  const maintenance = Boolean(env.STRIPE_SECRET_KEY);
  const changes = maintenance && activeParticipation;
  const sales = changes && env.COMPASSO_BILLING_ENABLED && !salesPaused;
  return {
    subscribe: sales,
    "buy-credits": sales,
    "resume-purchase": sales,
    "restore-renewal": sales,
    "change-plan": sales,
    "cancel-purchase": changes,
    "cancel-subscription": changes,
    "cancel-plan-change": changes,
    "preview-coordination": changes,
    "accept-coordination": sales,
    "decline-coordination": changes,
    refresh: maintenance,
    portal: maintenance && env.STRIPE_PORTAL_CONFIGURATION_ID.startsWith("bpc_"),
  };
}
