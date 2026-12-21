# Infraestrutura na Vercel

Desde 08/12/2026 os apps web do monorepo rodam na Vercel, no plano Hobby (gratuito), e o projeto `informach-apps` do Railway foi apagado no mesmo dia, depois da virada conferida. O projeto `sistema-zero` do Railway é outro e continua lá. Este documento é a fonte do "onde roda o quê". O passo a passo antigo do Railway continua em [`deploy-runbook.md`](deploy-runbook.md) só como histórico.

## Por que, e o limite que isso impõe

No Railway cada serviço ficava ligado 24 horas e cobrava pela memória parada: cerca de 40 serviços para dois usuários, mais de US$ 30 por mês. Na Vercel o app só gasta quando alguém usa.

**O plano Hobby só admite uso pessoal e não comercial.** Por isso a venda está pausada em todos os produtos: `SALES_PAUSED` em [`packages/config/src/sales.ts`](../packages/config/src/sales.ts). Retomar a venda é uma decisão da titular que vem junto com a troca para o plano Pro da Vercel (US$ 20 por mês). Os dois andam juntos: venda aberta no Hobby descumpre os termos.

## O que roda onde

| Peça | Onde | Observação |
|---|---|---|
| 10 apps Next (`admin`, `agenda-da-turma`, `cozya`, `missao-saber`, `bora-treinar`, `dia-de-estrela`, `conta`, `edi`, `recreio`, `informach-site`) | Um projeto Vercel por app, equipe `helena-oliveiras-projects`, Root Directory `apps/<app>`, Node 24, funções em `gru1` (São Paulo) | Configuração em `apps/<app>/vercel.json`. O projeto do site é o antigo `informach-site`, reaproveitado |
| Postgres 18 | Neon (Marketplace da Vercel, plano Free), recurso `informach-apps`, região `aws-sa-east-1` | `DATABASE_URL` é o pooler (PgBouncer em modo transação); `DATABASE_URL_UNPOOLED` é o endpoint direto |
| Redis | Upstash (Marketplace, plano Free), recurso `informach-apps-redis`, `gru1` | `REDIS_URL` (`rediss://`), o mesmo ioredis de antes |
| Crons | Worker Cloudflare `informach-cron` ([`infrastructure/cloudflare/informach-cron`](../infrastructure/cloudflare/informach-cron)) | Uma passada por hora; ver abaixo |
| Migrações | Dentro do build de produção de cada app ([`scripts/vercel/build.mjs`](../scripts/vercel/build.mjs)) | Ver abaixo |
| Domínios | Cloudflare só no DNS (nuvem cinza), CNAME para a Vercel | O proxy laranja não pode voltar: quebra o IP do visitante nos limites de tentativa (`packages/auth/src/client-ip.ts`) |
| Servidor do Morada | **Desligado** | WebSocket e disco próprio não cabem na Vercel. Código no repositório; religar exige um lugar com processo contínuo |

## Cotas do plano gratuito que guiam tudo

- **Vercel Hobby:** função de até 300 s, corpo de requisição de até 4,5 MB, 4 horas de CPU ativa e 1 milhão de invocações por mês, cron no máximo diário. **Passar da cota pausa a conta inteira por 30 dias.** Foi o que aconteceu em 20/12/2026, 00:21 UTC: 4,49 horas de CPU ativa em 12 dias, com o resto abaixo de 20% (invocações em 6%). A pausa só sai sozinha em 19/01/2027 ou com a troca para o Pro. Para ver o estado: `vercel billing usage` e o campo `softBlock` de `vercel api /v2/teams` (no Git Bash, com `MSYS_NO_PATHCONV=1`). O Hobby não separa o gasto por projeto na API.
- **Vercel Hobby, deploys:** 100 por dia na equipe inteira, e cada projeto conta o seu. Com 10 projetos, um push que crie deploy em todos gasta 10. Por isso o `vercel.json` de cada app desliga o deploy automático de qualquer branch que não seja a `main` (`git.deploymentEnabled`: `"**": false`, `"main": true`): até um deploy que o `ignoreCommand` cancela conta no limite. Em 08/12/2026 os pushes da branch da migração esgotaram o limite, e o merge seguinte só chegou a um projeto.
- **Neon Free:** 100 CU-hora por mês e 1 GB por projeto. O banco dorme depois de 5 minutos sem uso. Passar da cota suspende o banco até o mês seguinte.
- **Upstash Free:** 500 mil comandos por mês e 256 MB.

Consequências no código:

- **Nada pode chamar o banco a cada 5 minutos.** Os crons rodam no mesmo minuto de cada hora.
- **CPU ativa é o limite que aperta.** Cada app acordado do zero gasta CPU para subir, e cada `router.refresh()` renderiza a página no servidor. Por isso, depois da pausa de 20/12/2026: de hora em hora o Worker acorda cinco apps (eram nove), o resto roda de seis em seis horas; com o tempo real (SSE) de pé, o Dia de Estrela só se atualiza por relógio a cada 10 minutos na criança e 2 nos pais, e o sinal de vida do tablet é de 10 em 10 minutos; a tela inicial do Bastidores se atualiza a cada 5 minutos, e a conferência dos apps vale 5 minutos. A sonda agendada do Recreio (GitHub Actions) e o agendamento do Worker `informach-recreio-monitor` foram desligados.
- **Conexões que não envelhecem:** na Vercel o pool do Postgres é pequeno, fecha conexões ociosas em 5 s e segura a função acordada até isso acontecer (`serverlessPoolOptions` em `packages/db/src/serverless.ts`, o mesmo mecanismo do `attachDatabasePool` da Vercel, que não reconhece o `postgres`). Sem isso, a instância congelada entre requisições acordava com uma conexão que o Neon já tinha derrubado, e a primeira consulta falhava: em 08 a 10/12, horas inteiras de `ops.job_runs` ficaram sem registro. A espera para abrir conexão é de 30 s (`CONNECT_TIMEOUT_SECONDS`), o tempo de o Neon acordar. Falha de registro aparece no log da função como `job_run.record_failed`, com a causa do driver.
- **Tempo real com teto:** os fluxos SSE do Dia de Estrela (`/api/eventos`) e do pareamento do Bora Treinar fecham sozinhos em 280 s, e o navegador reconecta.
- **Corpo de até 4,5 MB:** anexo de recado da Agenda até 3 MB (`apps/agenda-da-turma/src/features/notices/limits.ts`, foto maior é reduzida no aparelho); áudio e foto do Cozya com teto de 4 MB.

## Deploy e migração

1. Push na `main`. Cada projeto Vercel recebe o push pelo GitHub.
2. Só a `main` cria deploy (`git.deploymentEnabled` no `vercel.json`). Na `main`, o `ignoreCommand` ([`scripts/vercel/ignore-build.mjs`](../scripts/vercel/ignore-build.mjs)) pula o app que a mudança não alcança (`turbo-ignore`).
3. `buildCommand` ([`scripts/vercel/build.mjs`](../scripts/vercel/build.mjs)): em produção, aplica as migrações pela URL direta (`pnpm --filter @informach/db db:migrate`), confere o OAuth do desktop no Edi (`setup:oauth`) e só então compila.
4. O deploy só entra no ar quando o build termina. No Hobby os builds da equipe rodam um de cada vez.

Isso substitui o portão `/api/ready` do Railway: lá o app novo não recebia tráfego enquanto o banco estivesse atrás; aqui a migração acontece antes da compilação. `/api/ready` e `/api/health` continuam existindo para diagnóstico. `/api/health` mostra o commit (`VERCEL_GIT_COMMIT_SHA`, via `@informach/config/deployment`).

Uma migração que falha derruba o build, e o deploy anterior continua no ar. Uma migração aplicada com build que falhou depois deixa o app antigo diante do banco novo, o mesmo caso que o Railway já aceitava: a pergunta é "o banco está atrás?", nunca "é diferente?".

## Crons

O Worker `informach-cron` faz `POST /api/jobs/<job>` em cada app com `Authorization: Bearer <CRON_SECRET da app>`, como os antigos serviços de cron do Railway. O plano está em [`src/plano.mjs`](../infrastructure/cloudflare/informach-cron/src/plano.mjs):

- **De hora em hora:** rotina da Agenda (com o cursor dos lotes) e o reenvio de e-mail dela, alertas do Dia de Estrela, lembretes do Bora Treinar e os encerramentos de conta dos cinco apps (a avaliação que abre um encerramento vale 30 minutos e venceria numa passada de seis horas). Cinco apps por hora.
- **De seis em seis horas (04, 10, 16 e 22 UTC):** reenvio de e-mail do Cozya e recuperação de envios travados dos dois apps, cobrança e manutenção da Conta, vigia do Bastidores, conciliação do Edi e manutenção do Recreio. Como a vigia só avisa na segunda conferência seguida fora do ar, uma queda pode levar até 12 horas para virar e-mail.
- **Diário, 04:00 UTC:** limpeza de autenticação, bloqueios do SendGrid e retenção do Cozya.
- **Segunda e terça:** resumo da equipe (11:00 UTC) e resumo das famílias da Missão Saber (12:00 UTC).

Um lembrete pode chegar até uma hora depois do horário marcado. As cadências esperadas pelo Bastidores estão em `apps/admin/src/features/operations/routines.ts`; mudou o Worker, mude lá.

Segredos do Worker: `CRON_SECRET_<APP>` (o mesmo `CRON_SECRET` do projeto Vercel da app) e `CRON_SENTRY_DSN`. Testes: `node --test infrastructure/cloudflare/informach-cron/worker.test.mjs`. Publicar: `npx wrangler deploy --config infrastructure/cloudflare/informach-cron/wrangler.jsonc`.

## Variáveis

Cada projeto tem as próprias variáveis de produção. As que vieram do Railway foram copiadas por [`scripts/vercel/migrar-env.mjs`](../scripts/vercel/migrar-env.mjs), que lista o que foi e o que ficou sem mostrar valores. Banco e Redis vêm das integrações. Para mudar uma variável: painel do projeto ou `vercel env add <NOME> production` dentro de uma pasta ligada ao projeto (`vercel link --project <app>`).

## Retomar a venda

1. Trocar a equipe da Vercel para o plano Pro.
2. Pôr `SALES_PAUSED = false` em `packages/config/src/sales.ts`.
3. Conferir se os crons precisam voltar a rodar a cada 5 minutos (no Pro, o próprio cron da Vercel roda a cada minuto) e se o Neon continua no Free.

## O que foi guardado do Railway

Antes de apagar o projeto, tudo que só existia lá foi copiado. Os arquivos estão cifrados com a chave age da titular (a mesma do backup diário, guardada fora do repositório):

| O quê | No computador da titular | No R2 (`informach-backups/railway/`) |
|---|---|---|
| Cópia final do banco (pg_dump, Postgres 18) | `informach-railway-final-2026-12-08.dump.age` | `banco-final-2026-12-08.dump.age` |
| Variáveis de todos os 40 serviços, incluindo as chaves de custódia do Recreio | `informach-railway-variaveis-2026-12-08.json.age` | `variaveis-2026-12-08.json.age` |
| Arte do Morada (volume `morada-arte`, 383 arquivos) | `informach-railway-morada-arte-2026-12-08.tgz.age` | `morada-arte-2026-12-08.tgz.age` |
| Buckets do Recreio (backups cifrados de hora em hora e o livro de direitos) | pasta `informach-railway-recreio-buckets-2026-12-08` (2,1 GB) | `recreio-buckets/` (livro de direitos e as três capturas mais recentes) |

Os buckets do Recreio já vêm cifrados com as chaves que estão no arquivo de variáveis. Os registros DNS `morada-server` e `_railway-verify.*` foram apagados. As ferramentas de backup do Recreio e o servidor do Morada ainda leem variáveis do Railway; ficam assim até voltarem a ter onde rodar.
