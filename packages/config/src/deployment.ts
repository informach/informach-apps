/**
 * Fatos do deploy que está servindo, lidos das variáveis que a plataforma
 * injeta. A Vercel é a casa dos apps desde dezembro de 2026; as variáveis do
 * Railway continuam lidas só enquanto a virada não termina, para que o mesmo
 * build sirva nas duas casas durante a transição.
 */
type Environment = Record<string, string | undefined>;

function first(...values: (string | undefined)[]): string | null {
  for (const value of values) if (value) return value;
  return null;
}

/** Commit que está servindo, ou `null` fora de uma plataforma (desenvolvimento local). */
export function deploymentCommit(environment: Environment = process.env): string | null {
  return first(
    environment.VERCEL_GIT_COMMIT_SHA,
    environment.GIT_COMMIT_SHA,
    environment.RAILWAY_GIT_COMMIT_SHA,
  );
}

/** Identificador do deploy na plataforma, ou `null`. */
export function deploymentId(environment: Environment = process.env): string | null {
  return first(environment.VERCEL_DEPLOYMENT_ID, environment.RAILWAY_DEPLOYMENT_ID);
}

/** Nome do ambiente para o Sentry e para os relatórios: `production`, `preview` ou o `NODE_ENV`. */
export function deploymentEnvironment(environment: Environment = process.env): string {
  return (
    first(environment.VERCEL_ENV, environment.RAILWAY_ENVIRONMENT_NAME, environment.NODE_ENV) ??
    "development"
  );
}

/**
 * Verdadeiro quando o processo roda numa plataforma de hospedagem (deploy de
 * produção ou de prévia). Os portões de ambiente usam isto para recusar uma
 * configuração local num serviço publicado, mesmo que `NODE_ENV` diga outra coisa.
 */
export function isHostedDeployment(environment: Environment = process.env): boolean {
  return Boolean(environment.VERCEL || environment.RAILWAY_ENVIRONMENT_ID);
}
