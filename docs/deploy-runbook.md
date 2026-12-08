# Runbook — Deploy de app no Railway

> **Histórico.** Desde dezembro de 2026 os apps rodam na Vercel e o projeto `informach-apps` do Railway foi desligado; a referência atual é [`infra-vercel.md`](infra-vercel.md). As partes de Stripe, Sentry e SendGrid deste runbook continuam valendo; as de Railway, não.

Passo-a-passo reproduzível, baseado no deploy real do `@informach/cozya` (2026-05-09) e replicado em `@informach/agenda-da-turma` (2026-05-14, em `agenda-da-turma.informach.com.br`). Documenta o que rodou via **Stripe MCP**, **Sentry MCP**, **Railway MCP/CLI** e o que precisou ser **manual no Dashboard**, com os gotchas que custaram tempo na primeira vez.

> **Como usar para um novo app** (admin, informach-site futuros): pular as fases marcadas **♻ reusa** quando a infra correspondente já existir (Postgres, Redis, Migrator, conta Stripe, conta SendGrid, etc.); seguir as fases **🆕 per-app** sempre.

---

## Migração Compasso em preparação — 10/11/2026

O titular esclareceu que não há clientes externos pagantes: o corte é interno para dois desenvolvedores. Isso simplifica a implantação, mas não autoriza apagar histórico: em 10/11 foram encontrados seis contratos internos ativos no Stripe live e um cancelado, com últimas faturas pagas de valor positivo. Conferir períodos/créditos e encerrar as renovações antigas no corte. Os novos mecanismos de transição comercial gradual e suas migrations não publicadas foram retirados; a retirada devolveu naquele momento o journal a 0141; as novas 0142–0150 pertencem ao ciclo de privacidade, não restauram a transição comercial retirada. Decisão e evidências no [registro financeiro](propostas/assinatura-web-2026-11-09/migracao-financeira.md).

Inventários não destrutivos, executados fora do Turbo e sem valores/identificadores sensíveis na saída:

```powershell
railway run --service Postgres --environment production -- pnpm --filter @informach/db exec tsx ../../scripts/compasso/financial-inventory.mjs
railway run --service Postgres --environment production -- pnpm --filter @informach/db exec tsx ../../scripts/compasso/stripe-inventory.mts --stripe-env ../../apps/agenda-da-turma/.env.local --stripe-key STRIPE_PROD_SECRET_KEY
```

O segundo comando lê uma credencial já disponível no arquivo local ignorado, dentro do processo; não copiar seu valor para argumentos ou documentação. O transporte só aceita GET nos endpoints declarados; ambos usam transação `READ ONLY`. O resultado Stripe cobre contrato e última fatura, não o histórico integral de captura/estorno. Identifica o modo consultado e recursos ausentes nesse modo; ausência não comprova inexistência em outra conta/modo. Esses comandos não migram nem cancelam nada.

A 0140 cria o schema `account` e duas tabelas vazias de avaliação de privacidade; a 0141 acrescenta índice de vencimento. Sem backfill ou alteração de conteúdo dos apps. O migrator aplica antes de promover os consumidores; `ai_mastra` continua fora do schemaFilter. A FK do ator é restritiva. Rollback conserva schema/tabelas; a versão anterior apenas deixa de coletar avaliações. Os cinco endpoints `/api/jobs/account-departure` exigem a credencial de cron de cada app, fixam o app no servidor e retornam somente contagens operacionais. Falha parcial precisa resultar em HTTP 503 e execução operacional com falha. A Conta solicita/acompanha respostas e expurga o cache pelo job próprio `account-maintenance`, 24 horas após vencer, em lotes de 100. Essa limpeza não afeta auditoria, identidade ou conteúdo dos produtos.

IaC prepara Conta, dois crons centrais e cinco workers derivados do catálogo sob `COMPASSO_LAUNCHED=false`. Ativar exige Dia de Estrela disponível, inclusive para avaliar dados de usuários anteriores à publicação. Nunca voltar a flag para false depois de provisionar: isso apagaria recursos. Cada cron usa referência ao segredo do próprio serviço, com prazos de conexão/execução; os sete jobs estão no Bastidores como aguardando implantação até o primeiro registro. No corte, retirar a indicação de pausa após conferir as execuções. O ensaio local da definição não substitui `railway config plan` contra o ambiente atual. Segredos ausentes não são criados por `preserve()`, e a cobrança permanece desabilitada durante a homologação.

O ciclo de identidade acrescenta 0136/0137: unicidade do teste por adulto e invalidação atômica de acessos/provas na troca de e-mail. Pré-condições e fronteira de rollback ficam no runbook da Conta. Não reabrir vendas ou anunciar privacidade integral apenas porque essa jornada passou localmente.

A migration aditiva 0138 acrescenta os pedidos de transferência da responsabilidade pelo cadastro comum. Aceites são individuais e preservam as permissões dos apps. Versões antigas sem a trava canônica da pessoa não são alvo seguro de rollback após uma transferência. O runbook da Conta documenta a ordem e os limites; nenhum responsável é alterado ao aplicar o DDL.

A 0139 acrescenta um marcador de seleção para conciliação de franquias antigas em `billing.subscriptions`, com índice. Não transforma saldos, contratos ou faturas. A coluna é nullable, sem backfill; o índice é criado pelo DDL normal e deve ser aplicado pelo migrator antes dos consumidores. Avaliar duração/trava no volume inventariado antes do corte. O marcador somente ordena tentativas; jamais utilizá-lo como confirmação financeira. Rollback de app conserva a coluna; a versão antiga perde a garantia de avanço diante de um lote com falhas persistentes.

O [runbook da Conta](../apps/conta/PRODUCAO.md) e o [registro da migração](propostas/assinatura-web-2026-11-09/implementacao.md) prevalecem sobre as instruções históricas de criar assinatura por app abaixo. Não provisionar novas vendas locais de Cozya/Agenda. O corte exige fechar migração financeira e privacidade, ensaiar recuperação e conferir os serviços reais antes de deploy.

Para Cozya, 0130/0131 acrescentam família, versão da tarifa e teto aceito às operações de IA. Linhas antigas conservam família nula e reconciliador anterior; não executar novamente uma operação antiga contra a carteira Compasso. O migrator aplica Drizzle e inicializa Mastra; retenção horária e resolução de reservas continuam requisitos. Readiness confere a última migration do build e não deve ser removido.

Agenda e Cozya usam o decoder compartilhado Sharp 0.35.5. Seus `next.config.ts` incluem `visionImageTracingIncludes("../..")`: tracing padrão no Windows levou o addon mas omitiu as DLLs, detectado no ensaio standalone. O helper inclui somente bibliotecas nativas dos pacotes `@img/sharp-*` instalados pelo pnpm. Verificar o carregamento no artefato final para a plataforma de implantação; copiar arquivos manualmente para um build de teste não corrige o deploy. Não usar `--no-optional` na instalação desses consumidores. Ambos limitam `experimental.cpus` a 2 para a coleta/geração de páginas do build, evitando multiplicar a árvore de módulos em 11 workers por padrão num host compartilhado; esse orçamento não reduz a concorrência de requisições em produção. Tipos, páginas, readiness e testes continuam obrigatórios.

## TL;DR — quem faz o quê

| Fase | Etapa | Como | Reusa entre apps? |
|---|---|---|---|
| 1.1 | Stripe live activation | Manual Dashboard | ♻ 1× por conta |
| 1.2 | Privacy + Terms URLs | Manual Dashboard | ♻ 1× por conta |
| 1.3 | Live Products + Prices | **Stripe MCP** (`stripe_api_execute`) | 🆕 per-app |
| 1.4 | Test mode Products + Prices | One-shot tsx script | 🆕 per-app |
| 1.5 | Restricted API key | Manual Dashboard (REST API não expõe) | 🆕 per-app |
| 1.6 | Customer Portal config | Manual Dashboard | ♻ 1× por conta |
| 2.x | SendGrid (domain, webhook, key, from) | Manual Dashboard | ♻ 1× por conta |
| 3.1 | Railway project | Manual Dashboard ("Deploy from GitHub") | ♻ 1× por monorepo |
| 3.2 | Postgres + Redis | Manual Dashboard (parte do project setup) | ♻ 1× por monorepo |
| 3.3 | App service config | Bloco do serviço em `.railway/railway.ts` + `railway config plan/apply` | 🆕 per-app |
| 4.1 | Postgres validation | **Railway MCP** (`list-deployments`, `list-variables`) | ♻ |
| 4.2 | Redis IPv6 quirk | **Railway MCP** (set `?family=0`) | ♻ |
| 4.3 | Migrator service | Bloco `migrator` em `.railway/railway.ts` | ♻ 1× por monorepo |
| 5.x | Env vars (per-app service) | **Railway MCP** `set-variables` (batch) + manual secrets | 🆕 per-app |
| 5.3 | Sentry project + DSN | **Sentry MCP** (`create_project`) | 🆕 per-app |
| 5.3 | Sentry auth token | Manual Sentry UI (UI-only por segurança) | ♻ pode reusar org-scoped |
| 6.1 | Custom domain (Railway) | Manual Dashboard | 🆕 per-app |
| 6.2 | DNS (Cloudflare) | Manual Cloudflare | 🆕 per-app |
| 7 | Price IDs em `packages/config/src/products.ts` | Manual edit + commit | 🆕 per-app |
| 8 | First deploy | Auto via push | 🆕 per-app |
| 9 | Migrations + seed | Migrator redeploy + verify | ♻ 1× por monorepo |
| 10 | Stripe Webhook | Manual Dashboard (Stripe + Railway) | 🆕 per-app |
| 11 | Cron services | Blocos `perAppCron`/`globalCron` em `.railway/railway.ts` | ♻ app novo entra em `APP_DOMAINS`, sem serviço novo |

---

## Pré-requisitos (1× por monorepo)

Antes do primeiro app:

- [ ] Conta Stripe live ativada (CNPJ, dados bancários BR)
- [ ] Conta SendGrid com Domain Authentication + Signed Event Webhook
- [ ] Conta Cloudflare (ou outro DNS) com domínio raiz `informach.com.br`
- [ ] Conta Railway (Pro plan recomendado pra produção)
- [ ] Conta Sentry com 1 organization
- [ ] Railway CLI instalado e autenticado: `npm i -g @railway/cli && railway login` (em terminal próprio com browser, não subprocess)
- [ ] Repo conectado ao Railway via GitHub App authorization

---

## Infraestrutura como código (Railway IaC)

Desde 17/10/2026 a configuração de todos os serviços do projeto `informach-apps` mora em [`.railway/railway.ts`](../.railway/railway.ts): apps, migrator, crons, Postgres, Redis e volumes. O Config as Code antigo (`railway.toml`/`railway.json`) foi descontinuado pelo Railway e deixa de ser lido em **01/12/2026**; serviços novos já não podem usá-lo. Os arquivos `apps/<app>/railway.toml`, `infrastructure/railway/migrator.toml` e os JSON de referência da Missão foram removidos.

Regras do arquivo:

- **É o projeto inteiro.** Não há `export const partial`. Recurso que sair do arquivo é apagado no próximo apply. Por isso todo apply passa antes por `railway config plan`, e qualquer linha de destroy é motivo para parar.
- **Segredos nunca entram no arquivo.** Variáveis que já existem no Railway ficam como `preserve()`. Valores não secretos e referências (`Postgres.env.DATABASE_URL`) podem ser declarados.
- **Valores padrão ficam de fora.** O Railway guarda reinício `ON_FAILURE` e sleep desligado como vazio; declarar esses valores cria diferença eterna no plano.
- **Ordem conta.** Reordenar `watchPatterns` aparece como mudança e redeploya o serviço.
- **Painel não é fonte de verdade.** Mudança feita no painel aparece como diferença no próximo plano e é desfeita pelo apply. Mudou no painel por urgência? Traga para o arquivo no mesmo dia.
- **Construtor é Railpack** em todos os serviços com build (Nixpacks foi descontinuado). O cron semanal da Missão usa Dockerfile próprio.
- **Config file path vazio.** Nenhum serviço aponta para arquivo de configuração; com o campo preenchido, o plano recusa o serviço.
- **Imagens por digest.** Os crons sem build usam `alpine/curl` e `node:24-alpine` fixadas por digest, nas constantes `CURL_IMAGE` e `NODE_IMAGE` do arquivo. Para atualizar, conferir o digest novo com `docker buildx imagetools inspect <imagem>:<tag>`, trocar a constante e passar pelo plano.

Comandos, a partir da raiz do repo (`railway link` no projeto `informach-apps`, ambiente `production`):

```bash
railway config plan            # só lê; mostra o que mudaria
railway config plan --verbose  # cada campo, valor antigo e novo
railway config apply           # roda um plano novo e pede confirmação
```

> **Gotcha Windows + Git Bash.** O SDK confere a versão do CLI executando `$_`, e o Git Bash preenche `$_` com o shim sem extensão, então o plano falha dizendo que o CLI é antigo. Rode pelo PowerShell: `$env:_ = "$env:APPDATA\npm\node_modules\@railway\cli\bin\railway.exe"; & $env:_ config plan`.

> **Imports TypeScript do catálogo.** A definição importa fontes do monorepo
> com resolução de bundler. No Node 24, executar somente o CLI pode falhar em
> `ERR_MODULE_NOT_FOUND` antes de consultar o provedor. Use o loader já instalado
> no projeto: `$env:NODE_OPTIONS = '--import tsx'` antes de `config plan`/`apply`.
> Não modificar imports compartilhados nem aplicar um plano que não foi avaliado.

> **Loader TypeScript (CLI 5.62.1/Node 24.15, 15/11).** Os imports locais da IaC não têm extensão; o motor Node sem loader falha em `packages/config/src/collections`. Na chamada do plano, usar `NODE_OPTIONS=--import tsx`, com o `tsx` já fixado no lockfile. No PowerShell, definir temporariamente `$env:NODE_OPTIONS = '--import tsx'` junto do caminho de `$env:_` acima e restaurar os dois valores ao terminar. Não atualizar dependências nem contornar a conferência de versão. Capturar JSON com variáveis redigidas em pasta ignorada, sem `--show-values`/`--decrypt-variables`.

> **Apply redeploya.** Cada serviço com mudança no plano ganha um deploy novo. Se houver deploys esperando aprovação (`NEEDS_APPROVAL`, commits de quem não é membro do workspace), alinhe o apply com a liberação desses commits.

### Migração do Config as Code (feita em 17/10/2026)

Feita sem redeploy, em produção, por volta de 15:40 UTC:

1. `railway config partials release edi`: a parcial `edi`, primeiro passo da adoção, foi liberada (só metadado). O ambiente não tem mais parciais nomeadas.
2. Em `@informach/cozya`, `@informach/agenda-da-turma`, `@informach/informach-site` e `migrator`, o Config file path foi esvaziado e os valores do arquivo foram gravados direto no serviço (construtor Railpack, build e start, healthcheck, reinício e watch paths). Gravar no serviço vale no próximo deploy e não dispara deploy.
3. `railway config plan` do projeto inteiro respondeu "Your Railway configuration is already up to date." para tudo, menos o bloco do Bastidores, que entrou no lançamento dele (abaixo).

A migração chegou à `main` com o PR #10 (`fb39612`), e os `railway.toml` saíram do repositório.

### Lançamentos atrás de constantes

O Recreio passou a separar provisionamento de lançamento em 13/11/2026: `RECREIO_PROVISIONED=true` inclui serviços/cron/volume já criados pelo plugin, `RECREIO_DOMAINS_CONFIGURED=true` preserva os vínculos públicos autorizados e `RECREIO_LAUNCHED=false` conserva as fontes de implantação desligadas. Não desligar essas constantes para rollback. Os segredos/referências e vínculos foram concluídos após autorização explícita; faltam DNS/certificados no Cloudflare, Sentry e prontidão do banco. O [registro operacional](recreio/railway-2026-11-13.md) inclui o estado confirmado e os quatro registros DNS. Isso não libera o migrator ou o corte Compasso.

Os lançamentos de 17/10/2026 usam `ADMIN_LAUNCHED` (Bastidores, ver `apps/admin/PRODUCAO.md`) e `EDI_RECONCILE_ACTIVE` (imagem do `cron-edi-reconcile`, ver `apps/edi/PRODUCAO.md`). Cada uma ficou falsa até o seu passo chegar, e virá-la para `true` com o apply foi o lançamento. As duas estão ligadas desde aquela data, a conciliação às 20:09 UTC e o Bastidores às 22:01 UTC, e o que está no ar é o arquivo com elas em `true`.

Nenhuma delas é chave de desligar. Com `ADMIN_LAUNCHED` em `false`, o apply volta o serviço ao esqueleto de antes do lançamento: apaga as variáveis do Bastidores, o domínio `admin.informach.com.br` e os crons `cron-admin-watch` e `cron-admin-weekly`, e recriar tudo exige refazer os segredos e o domínio no painel. Com `EDI_RECONCILE_ACTIVE` em `false`, o apply tira a imagem do `cron-edi-reconcile`. Um lançamento novo pode usar o mesmo padrão, e nunca se apaga o bloco de um serviço para limpar o plano: num arquivo do projeto inteiro, isso apaga o serviço.

A variável `RAILPACK_NODE_VERSION` (lida do `.nvmrc` pelo arquivo) foi criada no painel nos seis serviços com build na tarde da migração e está declarada.

---

## Fase 1 — Stripe (Products + Prices + key + portal)

### 1.1–1.2 Account-level (Manual Dashboard, 1×)

- Settings → Business settings → Public details (logo, suporte)
- Settings → Account details → Statement descriptor (≤22 chars, ex.: `INFORMACH PLT`)
- Settings → Public details → Privacy + Terms URLs apontando pra `informach.com.br/{privacidade,termos}`

### 1.3 Live Products + Prices via Stripe MCP

**Modelagem idiomática Stripe**: 1 Product por "thing", N Prices por variante. Para um app SaaS com cadência mensal/anual + credit packs:

- Product 1: `<App> Pro` (subscription) → 2 Prices (mensal + anual)
- Product 2: `<App> Créditos` (one-time) → 3 Prices (10/20/30 packs)

**Sequência**:

```
mcp__stripe__stripe_api_execute (PostProducts) → cria Product 1 + 2
mcp__stripe__stripe_api_execute (PostPrices)   → cria 5 Prices apontando pros 2 Products
mcp__stripe__list_prices (read-only verify)
```

**Campos de interesse no PostProducts**:
- `name`, `description` (marketing copy)
- `tax_code: "txcd_10000000"` (General Services, BR não usa Stripe Tax mas convém ter)
- `metadata.app = "<slug>"`, `metadata.kind = "subscription" | "credit_pack"`
- `images: ["<file-link-url>"]` (opcional, ver §1.3.1)

**Campos no PostPrices**:
- `currency: "brl"`, `unit_amount` em centavos (1490 = R$ 14,90)
- `recurring: { interval: "month" | "year" }` (subscription) ou omitido (one-time)
- `tax_behavior: "inclusive"` (BR — preço final ao consumidor)
- `nickname: "..."` (label no Dashboard, não exposto ao cliente)
- `metadata.product_id` = bate 1:1 com `Product.id` interno em `packages/config/src/products.ts`

#### 1.3.1 Logo nos products (opcional)

Stripe products aceitam `images: string[]` (URLs HTTPS), não upload direto. Caminhos:

- **Stripe Files API + FileLink**: upload PNG via `stripe.files.create({ purpose: 'product_image' })` → `stripe.fileLinks.create({ file })` retorna URL permanente. **Multipart upload não funciona via MCP** — precisa one-shot tsx ou upload manual no Dashboard depois.
- **URL pública existente**: se app já está deployed em algum lugar, pode usar `https://<domain>/logo.png`.
- **Pular**: rely no branding de conta (Settings → Branding) que aparece no header do Checkout.

**Cozya escolheu**: pular product images + upload manual no Dashboard depois (decisão de produto).

### 1.4 Test mode Products + Prices

⚠ **Stripe MCP fica fixado em 1 mode por sessão** (a chave configurada). Pra criar em test mode, escolher 1:

- **(a) Trocar a key do MCP** pra `sk_test_*` no config local + restart Claude Code
- **(b) Rodar one-shot tsx script** com `sk_test_*` do `apps/<app>/.env.local`. **Caminho usado pelo cozya** — script vivia em `packages/billing/scripts/setup-cozya-test-credit-packs.ts` (deletado pós-execução). Pattern: lê `STRIPE_SECRET_KEY` do env, cria Product + 3 Prices, imprime IDs.

Em ambos casos, mirror exato dos products live (mesma description/metadata).

### 1.5 Restricted API key (Manual)

Stripe REST API **não expõe** criação de restricted keys (UI-only por segurança). No Dashboard live mode:

1. https://dashboard.stripe.com/apikeys/create
2. Permissões mínimas (ver `packages/billing/PRODUCTION.md` §6.1):
   - Customers: R+W
   - Checkout Sessions: W
   - Customer Portal: W
   - Subscriptions: R+W
   - Payment Intents: R
   - Charges: R
   - Invoices: R
   - Webhook endpoints: R
   - Tudo o resto: None
3. Copiar `rk_live_*` (mostrado 1×). Vai como `STRIPE_SECRET_KEY` na Fase 5.

> **Gotcha**: o `apps/<app>/src/lib/env.ts` precisa aceitar `rk_*` E `sk_*`. Se ainda só aceita `sk_`, vai quebrar no Zod boot. Cozya foi corrigida no commit `28f36f3` (regex `/^(sk|rk)_(test|live)_/`).

### 1.6 Customer Portal (Manual, 1× por conta)

Settings → Billing → Customer portal → Configure (live + test). Habilita: update email/payment, view invoices, cancel (at period end). **Switch plans: OFF** inicialmente.

---

## Fase 2 — SendGrid (Manual, ♻ 1× por conta)

Não há MCP do SendGrid. Tudo Dashboard:

- 2.1 **Domain Authentication** (DKIM/SPF/DMARC) pro domínio raiz que vai mandar email
- 2.2 **Signed Event Webhook** com endpoint apontando pra `https://<app-domain>/api/webhooks/sendgrid` — **1 endpoint por app**, mas configura **só após domain custom estar live**
- 2.3 **API Key** (escopo `Mail Send` + `Suppressions`)
- 2.4 **From address** verificada (ex.: `no-reply@<authenticated-domain>`)

> **Gotcha**: se `SENDGRID_FROM` for de um domínio diferente do app domain (ex.: `@casaldevgames.com` em app `cozya.informach.com.br`), DMARC alignment estrito pode rejeitar/spam-folder. Funciona, mas vale alinhar long-term.

---

## Fase 3 — Railway project + service do app

Toda a configuração de serviço desta fase vive em `.railway/railway.ts`. Ver [Infraestrutura como código](#infraestrutura-como-código-railway-iac).

### 3.1 Project (Manual Dashboard, 1× por monorepo)

`railway add --repo <owner>/<repo>` falha com `Unauthorized` em CLI non-interactive (OAuth scope dependency). Caminho real: Dashboard → New Project → **Deploy from GitHub repo** → selecionar repo. Railway auto-detecta o monorepo e cria 1 service por package em `apps/`. Nomes ficam como `@informach/<app>`.

Renomear o project no Dashboard depois (ele gera nomes aleatórios estilo `ideal-dedication`).

### 3.2 Postgres + Redis (Manual Dashboard, 1× por monorepo)

Adicionar como database services no project. Railway gera senhas + URLs automaticamente. Vão ser referenciados via `${{Postgres.DATABASE_URL}}` e `${{Redis.REDIS_URL}}` (ver Fase 4 e 5).

### 3.3 Service do app

Cada app é um bloco `service("@informach/<app>", ...)` em `.railway/railway.ts`. Para Next.js com `output: "standalone"`, use o helper `standaloneNext("<app>")`: ele monta o build com `--prod=false` e a cópia de `public/` e `.next/static`, e o start com `HOSTNAME=0.0.0.0 node .../server.js`.

```ts
const meuApp = service("@informach/<app>", {
  source: main, // github(REPOSITORY, { branch: "main", checkSuites: false, rootDirectory: "/" })
  build: {
    builder: "RAILPACK",
    buildCommand: standaloneNext("<app>").buildCommand,
    watchPatterns: ["/apps/<app>/**", ...packages("auth", "db", "ui"), ...WORKSPACE_FILES],
  },
  start: standaloneNext("<app>").startCommand,
  // /api/ready, não /api/health: o ready confere que o banco está pelo menos
  // tão novo quanto este build (Fase 4.3). O health não toca o banco de propósito.
  healthcheck: "/api/ready",
  healthcheckTimeout: 30,
  replicas: { [REGION]: 1 },
  deploy: { restartPolicyMaxRetries: 3 },
  domains: ["<app>.informach.com.br"],
  env: { NODE_ENV: "production", DATABASE_URL: Postgres.env.DATABASE_URL, BETTER_AUTH_SECRET: preserve() },
});
```

Inclua o serviço em `resources` no fim do arquivo, rode o plano e aplique. Segredos são gravados à parte (Fase 5.3) e entram no arquivo como `preserve()`. No painel, só Networking sem Generate Domain (o domínio próprio vem na Fase 6).

> **Gotcha**: cada app tem seu `start:<app>` no root `package.json` (ex.: `start:cozya`). Confirmar que existe antes do primeiro deploy.

> **Gotcha port**: NÃO use `next start -p XXXX` no script `start` do app — Railway injeta `PORT` em runtime. `next start` (sem flag) lê `PORT` automaticamente. Cozya foi corrigida no commit `7cb800c`.

---

## Fase 4 — Postgres + Redis + Migrator

### 4.1 Postgres validation (Railway MCP, read-only)

```
mcp__Railway__list-deployments service=Postgres → status SUCCESS
mcp__Railway__list-variables    service=Postgres → contém DATABASE_URL
```

### 4.2 Redis com `?family=0` (CRÍTICO)

⚠ **Rede privada do Railway é IPv6-only**. `ioredis` (lib usada nos apps) defaulta `family: 4` no DNS lookup → falha com `ENOTFOUND redis.railway.internal`.

**Fix**: na variável do app service, usar reference + suffix:
```
REDIS_URL=${{Redis.REDIS_URL}}?family=0
```

> O sufixo `?family=0` força Node a resolver tanto AAAA (IPv6) quanto A (IPv4).

> **Gotcha naming**: documentação antiga fala de `REDIS_PRIVATE_URL` — esse var **não existe** no template Redis atual. Use `REDIS_URL` (já é privado, aponta pra `redis.railway.internal`).

### 4.3 Migrator service (♻ 1× por monorepo)

Service one-off que roda `pnpm db:migrate && pnpm db:seed && pnpm db:seed:reference` 1× e termina. `pnpm db:migrate` aplica Drizzle e inicializa o storage Mastra (`ai_mastra`) via `PostgresStore.init()`. `pnpm db:seed` popula `billing.credit_pricing`. `pnpm db:seed:reference` popula `agenda.{states, cities, schools}` (IBGE API + `escolas_inep.csv.gz` no repo root). Tudo idempotente — re-deploy quando schema/seed mudar.

O serviço é o bloco `migrator` de `.railway/railway.ts`: Railpack, build `pnpm install --frozen-lockfile --prod=false`, start `pnpm db:migrate && pnpm db:seed && pnpm db:seed:reference`, reinício `NEVER` e `DATABASE_URL` preservada. Os watch paths cobrem `packages/db`, os seeds de billing, `packages/ai-core` (storage do Mastra), `escolas_inep.csv.gz`, `package.json` e `pnpm-lock.yaml`, para rodar só quando schema, seed ou versão de dependência mudar.

Para rodar de novo sem mudar nada: Dashboard, migrator, Deployments, Redeploy.

> **Gotcha de ORDEM — coluna antes do código.** O migrator é um service
> separado, com watch path próprio. Um push que toca `packages/db` **e** um app
> dispara os dois **em paralelo**: não há barreira, e a janela em que o app novo
> está no ar com a migração ainda não aplicada é uma janela de **500 em toda
> tela que leia a coluna nova** — não de degradação parcial. Um `SELECT` do
> Drizzle projeta colunas explicitamente, então basta uma coluna faltando para a
> consulta inteira falhar.
>
> Quando a mudança **acrescenta** coluna (o caso comum: `ADD COLUMN` nulável,
> sem default), a migração é compatível com a versão que já está no ar. Então:
> **redeploy do migrator primeiro, conferir SUCCESS, só depois o app.** Em push
> único, segurar o deploy do app service até o migrator terminar.
>
> **O custo já foi pago uma vez.** Em 14/09/2026, das 14:53 às 15:06 UTC, a
> release `84bf571` da Agenda serviu `/dashboard` com `column
> notice_actions.subject_id does not exist`: app no ar com o código novo, banco
> ainda na forma anterior. Treze minutos de tela principal quebrada, com o
> healthcheck verde o tempo inteiro. Sentry: `AGENDA-DA-TURMA-F` (servidor) e
> `AGENDA-DA-TURMA-E` (a mesma requisição vista do navegador).
>
> **Desde 15/09/2026 isso não depende mais de alguém lembrar.** Os três apps
> apontam `healthcheckPath` para `/api/ready`, que chama `checkSchemaReadiness()`
> de `@informach/db`: ele confere o prefixo completo de recibos do journal
> **deste build** em `drizzle.__drizzle_migrations` e responde 503 enquanto o
> banco estiver atrás ou houver um buraco no histórico. O Railway então não troca a instância e a
> versão anterior segue servindo — a ordem vira propriedade do deploy, não
> disciplina do operador.
>
> Um banco mais novo pode passar se conservar todo o prefixo conhecido. Isso
> não comprova compatibilidade de rollback após DDL destrutivo; ela deve ser
> avaliada para a release. O migrator continua sendo um service à parte.
>
> Um migrator com Watch Paths pode não disparar num push que só mexe no app.
> Nesse caso o banco já está à frente e o `/api/ready` passa na hora. O 503 só
> aparece quando o app subiria antes da coluna existir — que é o caso que
> custava as telas.
>
> Quando a mudança **remove ou aperta** (drop, NOT NULL, rename), a ordem se
> inverte e a migração precisa ser quebrada em duas releases. Ver
> [contrato de migrações dos packages](arquitetura-packages.md).

No corte Compasso de novembro/2026, o push à main pode anteceder a manutenção.
O migrator reconhece o ambiente Railway por `RAILWAY_ENVIRONMENT_ID` e, enquanto
faltar o recibo `0162_military_dexter_bennett`, termina antes de DDL sem
`COMPASSO_CUTOVER_RELEASE=compasso-2026-11`. Gravar essa variável somente após
restaurar o backup real, conciliar os provedores e parar os escritores antigos,
conforme `apps/conta/PRODUCAO.md`; então redeployar o migrator. A ausência da
variável não bloqueia releases futuras quando esse lote já estiver completo.

O cliente Drizzle do migrator configura `application_name=informach-migrator`,
uma conexão, conexão em até 15 s, `lock_timeout=1000` e
`statement_timeout=60000` (valores em milissegundos no Postgres.js).
Esses parâmetros valem desde a abertura de cada conexão, inclusive reconexão;
não se configura `transaction_timeout` global, preservando o PG 16 dos demais
consumidores. Uma migração que disputa trava aborta e deve ser repetida depois
de resolver a contenção. Não ampliar os limites automaticamente. Erros do
driver são registrados por SQLSTATE, sem URL, SQL ou parâmetros; as recusas
controladas de histórico e corte conservam sua explicação operacional.

A 0164 do Recreio acrescenta somente o índice parcial de convites sem aceite.
O escritor de limpeza é outra entrega: conferir antes o recibo 165, índice
válido/pronto, término do migrator e prontidão dos consumidores. O rollback
do app conserva esse índice. Não alterar `COMPASSO_CUTOVER_RELEASE` para essa
entrega. [Contrato e provas](recreio/convites-retencao-2026-11-16.md).

> **Gotcha**: o migrator precisa de `tsx` (devDep) pra rodar `packages/db/src/migrate.ts` e `packages/ai-core/scripts/migrate-mastra-storage.ts`. O build usa `--prod=false` para instalar devDeps mesmo se alguém puser `NODE_ENV=production` no serviço.

> **Runtime**: em 17/10/2026 o Nixpacks legado resolveu Node 24.10 apesar do mínimo 24.15 do repositório. Todo serviço que builda o monorepo usa Railpack com `RAILPACK_NODE_VERSION`, que `.railway/railway.ts` lê do `.nvmrc`. Confira a versão efetivamente instalada no log do build.

---

## Fase 5 — Variables (per-app service)

### 5.1 Geração local de secrets

Bash/Git Bash:
```bash
openssl rand -base64 32   # BETTER_AUTH_SECRET
openssl rand -base64 32   # CRON_SECRET
```

PowerShell:
```powershell
[Convert]::ToBase64String((1..32 | ForEach-Object { Get-Random -Maximum 256 }))
```

### 5.2 Variables determinísticas (Railway MCP, batch)

```
mcp__Railway__set-variables service=@informach/<app> skipDeploys=true variables=[
  "NODE_ENV=production",
  "DATABASE_URL=${{Postgres.DATABASE_URL}}",
  "REDIS_URL=${{Redis.REDIS_URL}}?family=0",     # CRÍTICO ?family=0
  "BETTER_AUTH_SECRET=<gerado>",
  "BETTER_AUTH_URL=https://<app>.informach.com.br",
  "NEXT_PUBLIC_APP_URL=https://<app>.informach.com.br",
  "CRON_SECRET=<gerado>",
  "STRIPE_MODE=prod",
  "STRIPE_WEBHOOK_SECRET=whsec_PENDING_PHASE_10",  # placeholder até Fase 10
  "EMAIL_SANDBOX_MODE=live",
  "SENDGRID_FROM=no-reply@<authenticated-domain>",
  "LOG_LEVEL=info",
  "MASTRA_LOG_LEVEL=info",
  "OPENROUTER_HTTP_REFERER=https://<app>.informach.com.br",
  "OPENROUTER_X_TITLE=<App>",
  "CSP_ENFORCE=1",  # Apps com CSP per-request; Agenda defaulta para enforce em produção quando unset
  "NPM_CONFIG_PRODUCTION=false",  # CRÍTICO — sem isso, turbo+tsc não estão no build
]
```

> **Gotcha NPM_CONFIG_PRODUCTION**: sem essa var, pnpm pula devDeps quando `NODE_ENV=production` → build quebra com `turbo: not found`. Não tem nada a ver com runtime — só install behavior.

> **Gotcha STRIPE_WEBHOOK_SECRET**: o env validator do app exige `whsec_*` prefix. Placeholder `whsec_PENDING_PHASE_10` satisfaz boot. Substitui na Fase 10.

> **Gotcha BETTER_AUTH_URL/NEXT_PUBLIC_APP_URL**: devem ser **HTTPS + custom domain** desde o início (não `*.up.railway.app`). Não há "fallback inicial" que precisa atualizar depois — o cookie + CSP do Better Auth já vêm fechados pro hostname custom.

### 5.3 Secrets (Manual via CLI ou Dashboard — não passa pelo chat)

```powershell
railway variable set "STRIPE_SECRET_KEY=rk_live_..."        --service "@informach/<app>" --skip-deploys
railway variable set "SENDGRID_API_KEY=SG..."                --service "@informach/<app>" --skip-deploys
railway variable set "SENDGRID_WEBHOOK_PUBLIC_KEY=MFkwEw..." --service "@informach/<app>" --skip-deploys
railway variable set "OPENROUTER_API_KEY=sk-or-v1-..."       --service "@informach/<app>" --skip-deploys
railway variable set "SENTRY_AUTH_TOKEN=sntrys_..."          --service "@informach/<app>" --skip-deploys
```

### 5.4 Sentry — project + DSN via MCP, auth token manual

```
mcp__sentry__create_project organizationSlug=<org> teamSlug=<team> name=<app> platform=javascript-nextjs
  → retorna SENTRY_DSN
```

Setar via Railway MCP em batch:
- `SENTRY_DSN=<DSN>`
- `NEXT_PUBLIC_SENTRY_DSN=<mesmo DSN>`
- `SENTRY_ORG=<org-slug>`
- `SENTRY_PROJECT=<app>`

**`SENTRY_AUTH_TOKEN` é UI-only** (Sentry não expõe via API por segurança):
1. https://<org>.sentry.io/settings/auth-tokens/
2. Create New Token → scope `project:releases`
3. Copia `sntrys_*` → `railway variable set` no app

### 5.5 Confirmar `turbo.json` envs

`turbo.json tasks.build.env` enumera as vars que afetam o build (cache invalidation). Ao adicionar nova var build-relevante (lida em runtime via `@t3-oss/env-nextjs`), atualizar lá ou Turbo serve cache stale.

⚠ **Não** todas as vars vão pra `turbo.json` — só as que afetam **output do build**. Não incluir:
- `CSP_ENFORCE` (quando o app usa CSP per-request em proxy.ts; também entra no hash do build do Turbo)
- `NPM_CONFIG_PRODUCTION` (afeta install, não build output)

---

## Fase 6 — Custom domain + DNS

### 6.1 Add domain (Manual Railway)

Service `@informach/<app>` → Settings → Networking → Custom Domain → adicionar `<app>.informach.com.br`. Railway dá um CNAME target (ex.: `<service>.up.railway.app`).

### 6.2 DNS no Cloudflare

1. DNS → Records → adicionar CNAME `<app>` → target dado pelo Railway
2. **Proxy status**: todos os domínios da casa passam pelo proxy do Cloudflare (nuvem laranja): Cozya, Agenda, Missão Saber, Bastidores, Edi e o site, conferidos em 17/10/2026 pelo cabeçalho `Server: cloudflare` e `CF-RAY` de cada um. O certificado do Railway valida assim e os apps funcionam, inclusive o Bastidores. Um app novo segue o mesmo padrão. Se o certificado do Railway não validar durante a propagação, deixar o registro em DNS only até ele sair e depois voltar ao proxy.
3. **Rules → Redirect Rules / Page Rules**: confirmar que **não há regra wildcard** capturando `*.informach.com.br/*` que redireciona pra outro domínio.

> **IP de quem pede, atrás do proxy.** O caminho é visitante → Cloudflare → borda do Railway → app, e a borda do Railway reescreve `X-Forwarded-For` e `X-Real-IP` em todo pedido. Quem chega por IPv4 vem com o próprio endereço em `X-Real-IP` (a borda o tira do `CF-Connecting-IP` quando a conexão vem do Cloudflare); quem chega por IPv6 vem com `0.0.0.0`, e aí vale o `CF-Connecting-IP`. A regra mora em `packages/auth/src/client-ip.ts` e vale para o limite de tentativas do Better Auth, para o `.rateLimit` das server actions e para as rotas que contam por endereço. Até 18/10/2026 o Better Auth lia o `X-Forwarded-For`, não achava o endereço e dividia um contador só entre todo mundo (o aviso "Rate limiting could not determine a client IP" nos logs). Se esse aviso voltar, a borda mudou: conferir no log de pedidos HTTP do Railway (`srcIp`) o que ela registra. A origem do Railway só tem endereço IPv4 (sem registro AAAA), e é isso que torna seguro ler o `CF-Connecting-IP` quando o `X-Real-IP` vem `0.0.0.0`; se a origem ganhar IPv6, rever a regra.

> **Gotcha real do cozya**: havia uma regra wildcard antiga redirecionando `*.informach.com.br` → `informachnucleodeaprendizagem.com`. Subdomain novo retornava 301 antes de chegar no Railway. **Smoke test obrigatório**: `curl -sSL https://<app>.informach.com.br/api/health` — se vier 301 ou cert mismatch, há regra interceptando.

### 6.3 Confirmar BETTER_AUTH_URL / NEXT_PUBLIC_APP_URL

Já setados na Fase 5. Verificar via MCP `list-variables` que estão como `https://<app>.informach.com.br` (HTTPS, sem trailing slash).

---

## Fase 7 — Substituir `price_TODO_*` em `packages/config/src/products.ts`

Editar manualmente: cada Product do app tem `stripePriceId.{ dev, prod }` apontando pros IDs anotados nas Fases 1.3 e 1.4. Commit + push (auto-deploy via watchPath).

**Guard de boot**: o app **falha durante o bootstrap server-side** em produção se algum `price_TODO_*` sobrar (`isStripePriceIdConfigured` rejeita strings com prefix `price_TODO`). Não há como esquecer — boot trava com erro claro.

---

## Fase 8 — First deploy + falhas comuns

Push pra `main` → Railway detecta → service `@informach/<app>` entra em BUILDING → DEPLOYING → SUCCESS.

**Falhas comuns vistas no cozya** (escopo: o app deveria buildar limpo se Phases 1-7 foram OK, mas):

| # | Erro | Causa raiz | Fix |
|---|---|---|---|
| 1 | `SECURITY VULNERABILITIES DETECTED` | Railway scanner pega CVE em dep transitiva (ex.: `next@15.1.2` via `react-email@3.x`) | Bump da dep que puxa a versão antiga |
| 2 | `op ANY/ALL (array) requires array on right side` | `sql\`... = ANY(${jsArr})\`` em Drizzle/postgres-js gera `ANY(($1, $2))` (parameter row, não array) | Usar `inArray()` idiomático do Drizzle |
| 3 | `turbo: not found` | `pnpm install` pulou devDeps com `NODE_ENV=production` | `NPM_CONFIG_PRODUCTION=false` na env do service |
| 4 | `STRIPE_SECRET_KEY must start with 'sk_test_' or 'sk_live_'` | Zod schema não aceitava `rk_*` | Regex `/^(sk\|rk)_(test\|live)_/` em `env.ts` |
| 5 | `STRIPE_WEBHOOK_SECRET: Required` | Placeholder não setado | `whsec_PENDING_PHASE_10` (fix na Fase 10) |
| 6 | `Healthcheck failed (1/1 replicas never became healthy)` | Port hardcode em start script (`next start -p 3002`) | Drop `-p`, Next lê `PORT` env |
| 7 | `getaddrinfo ENOTFOUND redis.railway.internal` (warn durante build) | Build container fora da private network | **Não-blocker** — fallback passthrough do rate-limit absorve. Considerar lazy-init do Redis client futuro pra zerar noise. |
| 8 | `TypeError: Received an instance of Date` (em runtime, primeiro tick do cron) | `sql\`... = ${jsDate}\`` em raw template — postgres-js não serializa Date | `${jsDate.toISOString()}` em todas as ocorrências |

---

## Fase 9 — Verify migrations + seed

Migrator deploy (Fase 4.3) já rodou? Confirmar:

```
mcp__Railway__list-deployments service=migrator → último SUCCESS
mcp__Railway__get-logs        service=migrator logType=deploy → "credit_pricing: 7 inserted"
```

**Verify SQL** (read-only, via tsx + `railway run`):

```bash
# Script one-shot: packages/db/scripts/verify-prod.ts
# Lê DATABASE_PUBLIC_URL injetado pelo railway run --service Postgres
# Valida: 6 schemas, drizzle.__drizzle_migrations rows, billing.credit_pricing rows
```

Pattern do script — `postgres-js` direto (já dep do `@informach/db`), 3 queries simples. Deletar após validar.

---

## Fase 10 — Webhooks (Manual)

### 10.1 Stripe Webhook

1. Stripe Dashboard live → Developers → Webhooks → Add endpoint
2. URL: `https://<app>.informach.com.br/api/webhooks/stripe`
3. Events: `checkout.session.completed`, `customer.subscription.{created,updated,deleted}`, `payment_intent.succeeded`, `invoice.{paid,payment_failed}` (opcionalmente `charge.refunded`)
4. API version: `2026-04-22.dahlia` (literal — não "Account default")
5. Copiar Signing secret (`whsec_*`)
6. Railway: `railway variable set "STRIPE_WEBHOOK_SECRET=whsec_..." --service "@informach/<app>" --skip-deploys` (substitui o placeholder da Fase 5)
7. Trigger redeploy: `railway redeploy --service "@informach/<app>" --from-source -y`

### 10.2 SendGrid Webhook (Event Webhook + Signed)

Sem isso o app retorna **503 silencioso** em `POST /api/webhooks/sendgrid` (gate em `env.SENDGRID_WEBHOOK_PUBLIC_KEY`) — bounce/spam/unsubscribe não chegam ao DB. A suppression sync diária (Fase 11) pega a maioria dos casos, mas eventos em tempo real (delivery confirmation, unsubscribe imediato) ficam perdidos.

1. SendGrid Dashboard → Settings → **Mail Settings** → **Event Webhook** → "+ Create new webhook"
2. **HTTP Post URL**: `https://<app>.informach.com.br/api/webhooks/sendgrid`
3. **Events to be POSTed**: marcar `Delivered`, `Bounce`, `Dropped`, `Spam Report`, `Unsubscribe`, `Group Unsubscribe`. Não precisa de `Opened`/`Clicked` (nada no app reage a eles).
4. Status: **Enable**
5. **Signed Event Webhook**: toggle **ON**. SendGrid gera um par de chaves; copiar a **Verification Key** (formato PEM, começa com `-----BEGIN PUBLIC KEY-----`).
6. Railway: setar a chave **em uma única linha** (substituir quebras de linha por `\n` literal):
   ```bash
   railway variable set "SENDGRID_WEBHOOK_PUBLIC_KEY=$(cat sendgrid-pubkey.pem | tr '\n' '|' | sed 's/|/\\n/g')" --service "@informach/<app>" --skip-deploys
   ```
   ou colar no Dashboard com `\n` escapado. O verifier `verifySendgridSignature` lida com PEM bruto.
7. Trigger redeploy. Conferir nos logs: `POST /api/webhooks/sendgrid 200` quando SendGrid testa o endpoint.
8. **Validar manualmente**: SendGrid Dashboard → Mail Settings → Event Webhook → **Test Your Integration**. Esperar 200; se 403, key não bate; se 503, env var não foi propagada.

> **Gotcha PEM em env var**: Railway aceita newlines literais no Dashboard mas o CLI pode comer quebras. Validar com `railway variable get SENDGRID_WEBHOOK_PUBLIC_KEY` e conferir que tem `-----BEGIN PUBLIC KEY-----` + corpo base64 + `-----END PUBLIC KEY-----`.

> **Por que ECDSA e não HMAC**: SendGrid migrou pra Signed Event Webhook (RFC 8058, P-256). Não habilitar a parte "Signed" = webhook chega sem assinatura → handler retorna 403 (estamos sempre exigindo). Não há "shared secret" — só verificação assimétrica.

---

## Fase 11 — Cron services (♻ ADD, não recriar)

**Corte Compasso (revisão de 13/11/2026):** a tabela legada abaixo descreve os
jobs que ainda atendem os deployments antigos. No corte, retirar somente os sete
serviços financeiros substituídos, depois de transferir suas obrigações e
confirmar os novos jobs. E-mail, retenção, estudos, alertas e produtos independentes
permanecem. Serviços já preparados continuam no grafo mesmo com a fonte desligada;
uma flag de lançamento não é uma chave de rollback. Inventário, cadências,
preflight e limites em [infraestrutura Compasso](../apps/conta/INFRAESTRUTURA.md).
O plano remoto deve preservar todos os demais recursos, inclusive Recreio/Morada.

**Estratégia compartilhada dos apps web existentes**: 9 services atendem os contratos de manutenção abaixo. Um novo app só entra em `APP_DOMAINS` quando implementar cada contrato correspondente.

**Exceção Edi:** o desktop usa fatos financeiros e licenças assinadas, com reconciliação própria. `cron-edi-reconcile`, declarado em `.railway/railway.ts`, chama `POST /api/jobs/reconcile` a cada cinco minutos e é habilitado junto com a cobrança homologada. Não incluir o domínio Edi nos sete crons per-app por padrão. A limpeza global de autenticação, as suppressions e o webhook SendGrid compartilhados já abrangem as tabelas comuns. O retry genérico de e-mail exclui categorias `auth.*`; códigos OTP são reenviados pela pessoa, com os limites de autenticação. Ver [operação Edi](../apps/edi/PRODUCAO.md).

Além deles: `cron-cozya-retention` (hora em hora), `cron-agenda-routine` (lembretes da Agenda, a cada 5 minutos, roda `apps/agenda-da-turma/scripts/run-routine-job.mjs` numa imagem `node:24-alpine` fixada por digest; os lembretes saem por e-mail e, para quem ligou no aparelho, por push, com o par `VAPID_PUBLIC_KEY` e `VAPID_PRIVATE_KEY` do serviço da Agenda, gravado em 18/10/2026), `cron-missao-saber-billing` e `cron-missao-saber-weekly-report`, `cron-bora-treinar-billing` (a cada 5 minutos) e `cron-bora-treinar-lembretes` (de hora em hora, lembretes de treino e resumo semanal; o app escolhe as famílias pela hora local de cada uma), `cron-dia-de-estrela-alertas` e `cron-dia-de-estrela-billing` (a cada 5 minutos, alertas aos pais e cobrança em crons separados; declarados, mas só entram no projeto com `ESTRELA_LAUNCHED`), `cron-edi-reconcile` e, com o lançamento do Bastidores, `cron-admin-watch` (vigia, a cada 5 minutos) e `cron-admin-weekly` (resumo da semana, segunda e terça às 11:00 UTC).

**Corte Compasso da Agenda (preparado, não aplicado):** as preferências são por adulto/família e o cursor de `/api/jobs/routine` passa a ser o UUID da preferência. Não reaproveitar cursor antigo de usuário; iniciar uma execução nova, que o script atual já faz com cursor nulo. O job também retira saídas temporárias de IA vencidas após resolução da reserva. Conferir a execução do reconciliador de reservas da carteira e desse cron, além de readiness, antes de liberar IA após 0128. A migration preserva consentimento por vínculos históricos comprovados; não ligar canais para novas famílias automaticamente.

**Toda rotina agendada deixa registro.** As rotas `/api/jobs/*` chamadas pelos crons passam o trabalho por `recordJobRun({ app, job }, fn)` de `@informach/db` (em `src/lib/job-runs.ts` de cada app). Cada execução vira uma linha em `ops.job_runs`, só com números e booleanos do resultado e o nome da classe de erro, e o Bastidores mostra em Operação a última execução, o resultado e as rotinas atrasadas. Rota nova de rotina precisa entrar nessa lista e na tabela de rotinas do Bastidores (`apps/admin/src/features/operations/routines.ts`).

### Onde ficam

Os crons de manutenção são serviços de imagem `alpine/curl` sem build, fixada por digest (`CURL_IMAGE`), declarados em `.railway/railway.ts` pelos helpers `perAppCron(nome, agenda, rota)` e `globalCron(nome, agenda, rota)`. Agenda, start command e reinício `NEVER` vêm do arquivo; `CRON_SECRET`, `APP_DOMAINS` e `APP_URL` são variáveis do Railway (`preserve()`). Crons de um app só (`cron-cozya-retention`, `cron-missao-saber-billing`, `cron-missao-saber-weekly-report`, `cron-bora-treinar-billing`, `cron-bora-treinar-lembretes`, `cron-dia-de-estrela-alertas`, `cron-edi-reconcile`) têm bloco próprio; o de cobrança da Missão lê `apps/missao-saber/scripts/maintenance-cron.sh`, os dois do Bora Treinar leem `apps/bora-treinar/scripts/maintenance-cron.sh` e `apps/bora-treinar/scripts/lembretes-cron.sh`, o do Dia de Estrela lê `apps/dia-de-estrela/scripts/alertas-cron.sh` (variáveis `APP_ORIGIN`, `CRON_SECRET`, `SENTRY_DSN` e `SENTRY_ENVELOPE_URL`, como os da Missão), e o da Agenda, `apps/agenda-da-turma/scripts/run-routine-job.mjs`. O texto do script entra no start command quando o plano é montado: mudar o script e dar push não muda o cron; só vale depois de `railway config plan` e `railway config apply`.

**Tabela completa** (criticidade 🔴/🟡/🟢, escopo 🌐 global ou 🔁 per-app loop):

| Service | Cron (UTC) | Endpoint | Crit | Escopo |
|---|---|---|---|---|
| `cron-perapp-billing-release-reservations` | `*/5 * * * *` | `/api/jobs/billing-release-reservations` | 🔴 | 🔁 |
| `cron-perapp-billing-grant-monthly` | `45 3 * * *` | `/api/jobs/billing-grant-monthly` | 🔴 | 🔁 |
| `cron-perapp-email-retry` | `*/5 * * * *` | `/api/jobs/email-retry` | 🔴 | 🔁 |
| `cron-perapp-billing-dunning` | `0 */6 * * *` | `/api/jobs/billing-dunning` | 🟡 | 🔁 |
| `cron-perapp-billing-reconcile` | `0 3 * * *` | `/api/jobs/billing-reconcile` | 🟡 | 🔁 |
| `cron-perapp-email-recover-stale` | `*/30 * * * *` | `/api/jobs/email-recover-stale` | 🟡 | 🔁 |
| `cron-perapp-billing-expire-bonus` | `30 3 * * *` | `/api/jobs/billing-expire-bonus` | 🟢 | 🔁 |
| `cron-global-auth-cleanup` | `0 4 * * *` | `/api/jobs/auth-cleanup` | 🟢 | 🌐 |
| `cron-global-email-suppression-sync` | `0 5 * * *` | `/api/jobs/email-suppression-sync` | 🟢 | 🌐 |

**Start Command, global** (1 chamada):
```sh
sh -c 'curl -fsS -X POST -H "Authorization: Bearer $CRON_SECRET" "https://${APP_URL}/api/jobs/<endpoint>"'
```

**Start Command, per-app loop** (a falha em um app não impede a chamada aos outros, mas a execução sai com código 1 e o Railway a marca como falha):
```sh
sh -c 'failed=0; for d in $APP_DOMAINS; do curl -fsS -X POST -H "Authorization: Bearer $CRON_SECRET" "https://${d}/api/jobs/<endpoint>" || { echo "Failed for ${d}, continuing" >&2; failed=1; }; done; exit $failed'
```

O loop anterior terminava com `|| echo ...` e saía com 0 mesmo quando um app falhava, então o Railway mostrava sucesso. O comando acima é o que o `perAppCron` declara desde 17/10/2026 (branch `fix/infra-review`) e passa a valer no Railway com o apply dessa mudança, junto com as imagens por digest.

> **Gotcha shell expansion**: em services image-based (`alpine/curl`) o Start Command precisa chamar `sh -c` quando usa variáveis (`$CRON_SECRET`, `$APP_URL`, `$APP_DOMAINS`). Sem isso, o `curl` recebe literalmente `https://${APP_URL}/...` e falha com `curl: (3) URL rejected: Bad hostname`.

> **Gotcha copy-paste**: tabs em markdown viram múltiplos espaços ao copiar pro Dashboard, e `Authorization: Bearer  $CRON_SECRET` (mais de 1 espaço) falha no `rejectUnauthorizedCron` (strict equality em `lib/cron.ts:4`). **Conferir 1 espaço entre `Bearer` e `$CRON_SECRET`** após colar.

### Adicionar app novo

**Não criar novos cron services**. Em cada um dos 7 cron-perapp, edite a variável `APP_DOMAINS` (separada por espaço), acrescentando o domínio do app novo, por exemplo `APP_DOMAINS=cozya.informach.com.br agenda-da-turma.informach.com.br <app-novo>.informach.com.br`. Só entra quem tem as sete rotas `/api/jobs/*` desses crons; a Missão Saber e a Suíte Edi têm rotinas próprias e ficam de fora. A variável não aparece no plano porque está como `preserve()`; agenda, comando e reinício continuam no arquivo. O loop `for d in $APP_DOMAINS` itera os domínios novos automaticamente.

Globais (`auth-cleanup`, `email-suppression-sync`): **nada a fazer**. `APP_URL=cozya.informach.com.br` continua válido — o endpoint opera em schemas compartilhados (`core.users`, `core.email_suppressions`) que cobrem todos os apps com 1 chamada.

---

## Pós-deploy (housekeeping)

### Sentry tunnelRoute (recomendado)

Adicionar em `apps/<app>/next.config.ts`:
```ts
withSentryConfig(nextConfig, {
  // ...
  tunnelRoute: "/monitoring",
  // ...
})
```

Eventos do client tunelados via same-origin (`/monitoring`) em vez de `*.ingest.sentry.io`. Adblockers (uBlock, AdGuard) bloqueiam o domínio Sentry — sem tunnel, perde ~10-30% de erro de users.

### `/api/health` com commit SHA

Handler já implementado em cozya (`apps/cozya/src/app/api/health/route.ts`):
```ts
commit: process.env.GIT_COMMIT_SHA ?? process.env.RAILWAY_GIT_COMMIT_SHA ?? null
```

`RAILWAY_GIT_COMMIT_SHA` é auto-injetado em runtime quando service tá conectado a GitHub. Replicar o pattern em apps novos.

### Smoke test final

```bash
curl -sSL https://<app>.informach.com.br/api/health
# Esperado: {"status":"ok","app":"<app>","commit":"<sha>","timestamp":"..."}

curl -sSL https://<app>.informach.com.br/api/ready
# Esperado: {"status":"ready","app":"<app>","schema":{"expected":"00NN_...","applied":"00NN_..."}}
# 503 com reason "behind" = o migrator ainda não rodou esta release (Fase 4.3).
```

Conferir no Sentry (https://<org>.sentry.io/projects/<app>) que não há issues `unresolved firstSeen:-1h` após o boot.

---

## Quick reference: gotchas que custaram tempo no cozya

Em ordem de impacto:

1. **Cloudflare wildcard redirect rule** interceptava o subdomain antes de chegar no Railway. Sem smoke test no DNS, o app fica "no ar" mas inacessível. Sempre `curl https://<domain>/api/health` após DNS propagar.
2. **`?family=0` no REDIS_URL** — IPv6-only network do Railway + ioredis IPv4 default = `ENOTFOUND`. Custou ~30min na primeira vez por não estar documentado claramente.
3. **`NPM_CONFIG_PRODUCTION=false`** — devDeps são necessárias no build (turbo, tsc). Sem isso, build quebra com mensagem misleading "turbo: not found".
4. **`rk_*` na validação STRIPE_SECRET_KEY** — restricted keys são recomendadas pra prod mas o env validator inicial só aceitava `sk_*`.
5. **DNS antes dos crons** (Bora Treinar, 31/10/2026). Cron que roda antes do CNAME existir faz o resolvedor do Railway guardar NXDOMAIN para o registro A por até 30 minutos. O AAAA resolve, mas o container não sai por IPv6, então o `curl` falha com "Could not connect to server" em ~60 ms enquanto o domínio responde de qualquer outro lugar. Criar o CNAME antes do `railway config apply` que cria os crons, ou esperar o cache vencer; o log `dns` do serviço mostra o NXDOMAIN.
6. **Variáveis de banco e Redis por referência.** Copiar o valor resolvido de outro serviço fixa a URL e o serviço fica sem ligação com Postgres e Redis no canvas. Gravar `${{Postgres.DATABASE_URL}}` e `${{Redis.REDIS_URL}}?family=0`; para copiar de outro serviço, ler com `unrendered: true` na API (ver `apps/bora-treinar/scripts/production.py`).
5. **Port hardcode em `start` script** — `next start -p 3002` ignora `PORT` env do Railway, healthcheck nunca passa. Drop `-p`.
6. **CVE block do Railway scanner** — `next@15.1.2` puxado transitivamente. Bumpar o pacote raiz que puxa a versão vulnerável.
7. **Drizzle SQL `ANY()` array bug** — `sql\`... = ANY(${jsArr})\`` gera SQL inválido. Usar `inArray()`.
8. **postgres-js Date serialization** — `sql\`... = ${jsDate}\`` falha em runtime (não em test com fake-db). Sempre `${jsDate.toISOString()}`.
9. **Tabs viram multi-space ao colar** start commands com `Authorization: Bearer ${CRON_SECRET}` no Dashboard. Conferir 1 espaço.
10. **`STRIPE_WEBHOOK_SECRET` required no boot** mas Webhook só configurado na Fase 10. Placeholder `whsec_PENDING_PHASE_10` resolve.

---

## Referências cruzadas

- `packages/billing/PRODUCTION.md` — checklist Stripe-side detalhado
- `packages/auth/PRODUCTION.md` — auth + Redis + cron pattern genérico
- `packages/emails/PRODUCTION.md` — SendGrid + webhook setup
- `apps/<app>/CLAUDE.md` — config específica do app (env vars, rate limits, modelos AI)
- `CLAUDE.md` (root) — convenções monorepo + turbo.json env list

### Compasso — migrations de participação web (10/11/2026, ainda locais)

`0142_web_participation` cria o estado/revisão web separado da identidade global; `0143_ai_web_participation_revision` acrescenta a revisão de admissão aos recibos de IA e ao cache HTTP Cozya, com zero para registros anteriores. Esses nomes substituem os números usados por migrations contratuais não publicadas e retiradas do checkout; as migrations contratuais nunca foram aplicadas em produção. Conferir nomes/hashes do journal, não inferir pelo número isolado. A criação é aditiva e as colunas usam default constante; o CHECK exige leitura de validação nas tabelas de recibos. Aplicar pelo migrator e respeitar readiness dos consumidores. Ainda não há executor/rota pública de congelamento ou encerramento: provisionar migrations não autoriza disparar exclusão de usuários. Não publicar isoladamente a UI de confirmação antes de integrar reavaliação, limpeza, dispositivos, reservas e retomada. Rollback de aplicação não desfaz uma participação congelada: não executar congelamento enquanto houver consumidor antigo sem o bloqueio transacional.

### Compasso: revisão de credenciais (0144, 10/11/2026)

`0144_web_credential_revision` acrescenta inteiros não negativos, com valor inicial zero, aos aparelhos de Missão/Dia e links de calendário da Agenda. O valor zero conserva somente credenciais de uma participação nunca suspensa; depois de qualquer transição elas exigem emissão nova. DDL aditiva, sem alteração de conteúdo ou de OAuth desktop. Migrator deve concluir antes dos apps, com `/api/ready` preservado. Não voltar a uma versão que ignora revisão quando houver contas suspensas/retomadas. Gerada pelo Drizzle; aplicação até aqui somente em bases descartáveis. Não é a migration contratual de mesmo número retirada antes da publicação.

### Compasso: coordenador de encerramento (0145, 10/11/2026)

`0145_web_closure_coordinator` cria pedidos e etapas na área `account`, com restrições de estado, consentimento, posse e conclusão. Não executa exclusão, não cria pedidos para usuários existentes e não modifica contratos. O vínculo ao usuário é restritivo; o identificador da avaliação anterior é proveniência sem FK, permitindo o expurgo independente do cache de avaliações. A migration é aditiva, gerada pelo Drizzle, aplicada somente em bases descartáveis. Núcleo interno verificado; adapters, UI e jobs ainda em integração. Não ativar encerramento enquanto faltar qualquer domínio do catálogo. Rollback de aplicativo não cancela pedidos nem reabre participação; retomar sempre pelo coordenador e seus recibos. Não apagar as tabelas para recuperar uma operação.

### Dia de Estrela: revisão das entregas push (0146, 10/11/2026)

`0146_estrela_delivery_revision` adiciona revisão não negativa às entregas, com default zero, sem reenviar notificações. Gerada pelo Drizzle e aplicada somente em base descartável. Coluna aditiva com default constante; o CHECK exige validação das linhas. O app precisa desse schema antes da promoção. Claims de envio duram 60 segundos (timeout do provedor de 10 segundos); retomada/limpeza aguarda claims em curso e invalida os abandonados, preservando deduplicação na retomada. Destinatário, revisão, assinatura push existente e prazo são conferidos antes do envio. Não é possível recolher notificações já aceitas pelo provedor. Rollback não pode restaurar código que ignora a revisão se houver suspensão/retomada. Nenhuma rota de encerramento foi habilitada por essa migration.


### Agenda: revisão das entregas (0147, 10/11/2026)

`0147_agenda_delivery_revision` acrescenta revisão não negativa, default zero, aos recibos de notificações. DDL gerada pelo Drizzle e testada somente em PostgreSQL descartável. Coluna aditiva; o CHECK valida linhas existentes. Aplicar pelo migrator antes de promover o app; a mudança não reenvia mensagens. Admissão usa tempo operacional, e a tentativa expira em dez minutos, independente da data de referência do lembrete. Rollback para código sem revisão é incompatível com suspensão/retomada. Conta/encerramento ainda não habilitados.

#### Compasso — 0148, leitor de recados (local, 10/11/2026)

A `0148_agenda_notice_revision` adiciona a revisão de participação em `agenda.notices`, com default 0 e CHECK não negativo. Gerada pelo Drizzle; nenhuma transformação de conteúdo ou efeito Stripe. A gravação de novas saídas exige a revisão capturada na admissão, impedindo reaproveitar uma resposta anterior ao congelamento após retomada. Executar pelo migrator compartilhado antes de promover o consumidor e manter `/api/ready`. O DDL precisa de lock de tabela; programar com o restante do corte interno. Rollback de código que desconheça a revisão reabre essa fronteira de segurança: não promover versão anterior com pedidos de encerramento em curso. Produção ainda não alterada.

### Compasso: recibos de encerramento financeiro (0149, 10/11/2026)

`0149_compasso_closure_receipts` é aditiva e cria somente a tabela de recibos financeiros, suas duas FKs restritivas e checks de revisão/hash. Foi gerada pelo Drizzle e não altera dados atuais. Aplicar pelo migrator antes dos consumidores, preservando readiness. A confirmação financeira é separada da autorização do coordenador e não apaga fatos fiscais nem créditos. Rollback de código não desfaz cancelamento já confirmado no provedor: antes da exposição pública, concluir jobs, recuperação e homologação de falhas. Vendas desabilitadas não devem interromper manutenção de contratos existentes. A integração atual continua local; nenhum cancelamento live foi executado. Contrato em `docs/propostas/assinatura-web-2026-11-09/encerramento-financeiro.md`.

### Compasso 0150 — retomada após mudança de escopo (local, 10/11)

A migration gerada acrescenta `plan_revision`, `account.web_closure_consents`, amplia os estados/constraints do coordenador e troca a chave primária de `billing.collection_closure_receipts` para incluir a impressão da seleção. Não remove histórico nem normaliza dados de clientes. Constraints antigas são apenas ampliadas. A troca da chave exige trava da tabela; as tabelas são novas nesta frente e ainda não foram publicadas.

Não manter o writer antigo de recibos financeiros em execução depois de aplicar a 0150: seu `ON CONFLICT` usa a chave anterior. No corte, interromper as rotinas afetadas, executar o migrator e promover a composição completa antes de reativá-las. Readiness deve permanecer ativa. Um rollback de código precisa conservar o contrato novo dos recibos e reconhecer os estados novos; não apagar consentimentos, voltar a uma chave incompatível com provas já criadas nem reabrir uma participação parcialmente apagada. A operação externa de cancelamento não é revertida por rollback do banco. A verificação local aplicou as migrations somente em PostgreSQL descartável; nenhuma ação remota foi executada.

### Restauração ensaiada localmente para o Compasso

`pnpm compasso:test:restore` é um ensaio sintético e local: exige Docker Desktop com contexto local e imagem `postgres:18-alpine` já presente, cria container identificado e temporário, testa `pg_dump`/`pg_restore` a partir de 0079 e migra origem/restauração separadamente. A versão principal 18 coincide com a observada em produção em leitura em 10/11; confirmar novamente no corte. Não lê `.env` nem aceita URL de banco; nunca o substitua por credenciais de produção. O histórico e as limitações ficam no [ensaio de restauração](propostas/assinatura-web-2026-11-09/ensaio-restauracao.md). A cópia não inclui ownership/ACL; antes do corte, conferir retenção, backup real e restauração em destino isolado com papéis e permissões adequados. Mesmo uma restauração conferida não reverte pagamentos ou cancelamentos já executados: preservar recibos e reconciliar fatos externos antes de qualquer reabertura.

### Índice de proveniência para o corte

A migration gerada `0151_compasso_legacy_source_index` cria somente o índice btree `family_migration_sources_group_idx` em `(group_id, app, source_owner_id)`. A busca de contratos antigos começa pelo grupo, mantendo o escopo da família e evitando uma varredura global crescente por contratação. O DDL usa `CREATE INDEX` normal, sujeito a lock e duração proporcionais ao volume. Aplicar pelo migrator na janela revisada do corte, medir o volume real e manter readiness; não usar `db:push` nem editar o SQL gerado. A migration foi gerada localmente e ainda não foi aplicada em produção.
