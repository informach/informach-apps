# Bora Treinar no celular

O Bora Treinar como app Android (APK), para a família usar no próprio celular sem conta, sem
senha e sem internet. Os dados ficam num SQLite dentro do aparelho. Nasceu em 22/12/2026, com a
Vercel Hobby pausada por CPU: os apps só são usados pela casa, e o treino não precisa de servidor.

## Como funciona

O app reaproveita o código do `apps/bora-treinar` sem copiar: motor do treino, câmera (MediaPipe),
instrutor 3D, catálogo, telas, conquistas, desafios e até os serviços que gravam um treino
(`features/sessoes/service.ts`, `features/desafios/service.ts`, `features/perfil/service.ts`).
Assim a progressão, as metas conferidas e as conquistas são as mesmas do app web.

O que fala com o servidor tem uma versão local em `src/substitutos`, no **mesmo caminho relativo**
de `apps/bora-treinar/src`. O plugin `bora-celular:substitutos` do `vite.config.ts` troca o
módulo na hora do build, tanto para `@/features/...` quanto para `./repository`:

- `features/*/repository.ts`: as mesmas funções, em SQL do SQLite (`src/banco`).
- `features/*/actions.ts`: as server actions viram funções comuns com o mesmo formato de resposta
  (`src/acao.ts`), e avisam as telas para recarregar (o papel do `revalidatePath`).
- `features/billing/planos.tsx`: tudo liberado (`ACESSO_LOCAL` em `src/local.ts`), sem folha de
  planos. Até 4 perfis.
- `components/top-nav.tsx`: "Ajustes" no lugar de "Conta e plano".

As páginas do servidor (`src/app/(app)`) viram rotas do react-router em `src/rotas.tsx`, com o
mesmo carregamento de dados, feito no banco do aparelho (`useDados` em `src/dados.tsx`).
`next/link`, `next/navigation` e `next/dynamic` são adaptadores em `src/shims`. "Quem vai
treinar?" (`src/rotas/perfis.tsx`) e Ajustes (`src/rotas/ajustes.tsx`) são próprios: o perfil
nasce aqui com nome e cor, sem a central de pessoas.

**Ao mudar o app web:** se uma tela passar a importar outro módulo de servidor, o build do celular
quebra ou leva código de servidor. Rode `pnpm --filter @informach/bora-treinar-celular build` e
crie o substituto no mesmo caminho. Se mudar a assinatura de uma função de repositório usada por
um serviço, mude o substituto também; os testes daqui pegam a maior parte disso.

### Banco

`src/banco/esquema.ts` espelha `packages/db/src/schema/bora-treinar.ts` com os mesmos nomes de
tabela e coluna (datas em milissegundos, JSON em TEXT). Migração nova é um item a mais em
`MIGRACOES`, nunca edição de um item que já rodou. Três motores com a mesma interface: o plugin
`@capacitor-community/sqlite` no Android, `sql.js` no navegador (só para desenvolver, guardado no
localStorage) e `node:sqlite` nos testes.

Escritas passam por uma fila (uma conexão só); dentro de `transacao`, quem recebe `tx` grava
direto. Chamar `executar` sem `tx` dentro de uma transação trava: passe o `tx` adiante.

### O que muda em relação ao web

- Sem login, conta, assinatura, e-mail, Sentry, Redis, crons, termos e privacidade.
- Sem "Celular como câmera" (pareamento com a TV), que precisa de servidor. A opção some por CSS
  (`src/celular.css`).
- Lembretes por notificação do próprio celular (`src/nativo/lembretes.ts`), não exatos: o Android
  entrega com até 1 hora de folga e não pede a permissão de "Alarmes e lembretes".
- A voz do instrutor usa a voz do Android (`@capacitor-community/text-to-speech`) e a tela fica
  acesa pelo `@capacitor-community/keep-awake`: `src/nativo/fala.ts` instala `speechSynthesis` e
  `navigator.wakeLock` por cima dos plugins, porque a WebView não tem.
- A contagem pela voz depende do reconhecimento do navegador, que a WebView do Android não oferece;
  o player mostra a ajuda de "indisponível". Câmera e toque contam normalmente.
- Sem fila offline: o banco é local, então uma recusa mostra o motivo e uma falha do SQLite deixa
  "Tentar salvar novamente" com o treino na tela (`src/substitutos/features/sessoes/fila.ts`).
- "Seus dados" no Progresso leva ao backup em Ajustes, no lugar da exportação da conta.
- O botão Voltar do Android faz o mesmo que o Voltar do controle da TV (`src/nativo/voltar.ts`).
- Backup em Ajustes: "Salvar backup" gera um JSON e abre a folha de compartilhar; "Juntar um
  backup" traz perfis e treinos de outro celular sem apagar nada (`src/backup.ts`).

## Rodar e verificar

```sh
pnpm --filter @informach/bora-treinar-celular dev        # navegador, porta 3017, banco sql.js
pnpm --filter @informach/bora-treinar-celular test       # banco local + testes do motor do web
pnpm --filter @informach/bora-treinar-celular typecheck
pnpm --filter @informach/bora-treinar-celular build
```

## Gerar o APK

Precisa, uma vez por máquina, do JDK 21 e do Android SDK (sem Android Studio):

```sh
winget install Microsoft.OpenJDK.21
# Android SDK: baixe as command-line tools em
# https://developer.android.com/studio#command-line-tools-only, descompacte em
# %LOCALAPPDATA%\Android\Sdk\cmdline-tools\latest e rode:
sdkmanager --licenses
sdkmanager "platform-tools" "platforms;android-35" "build-tools;35.0.0"
```

Depois:

```sh
pnpm apk:bora-treinar     # na raiz; gera apps/bora-treinar-celular/release/bora-treinar-<versão>.apk
```

O script (`scripts/apk.mjs`) faz o build web, `cap sync android` e o `assembleRelease` assinado. A
versão do APK é a do `package.json`: **suba a versão a cada APK novo**, senão o Android recusa
instalar por cima.

**Chave de assinatura:** fica fora do repositório, em
`D:/HELENA/chaves/bora-treinar-celular.jks` com a senha em `bora-treinar-celular.properties` ao
lado (outro caminho: variável `BORA_CELULAR_CHAVE` apontando para o `.properties`). Guarde as duas
coisas: sem a mesma chave, o celular não aceita a atualização e seria preciso desinstalar, o que
apaga os dados (faça um backup antes).

## Instalar no celular

1. Passe o APK para o celular (Drive, WhatsApp para você mesmo, cabo USB).
2. Abra o arquivo no celular. Na primeira vez o Android pede para permitir "instalar apps
   desconhecidos" para o app que abriu o arquivo (Drive, Arquivos, Chrome): permita.
3. Toque em Instalar. Se o Play Protect avisar que não conhece o app, toque em "Instalar assim
   mesmo" (ele não está na Play Store, por isso o aviso).
4. Para atualizar, instale o APK novo por cima: os dados continuam.

## Verificado em 22/12/2026

Emulador Android 15 (API 35, x86_64): abrir, criar perfil, primeiro acesso, Início com o instrutor
3D, tela do treino, câmera abrindo no player com o detector procurando a pessoa, prática contada à
mão gravada no SQLite com conquista, atualização por cima mantendo os dados, Voltar do Android,
backup abrindo a folha de compartilhar e lembretes agendados. Sem áudio no emulador: a voz do
Android só pode ser conferida num celular de verdade.
