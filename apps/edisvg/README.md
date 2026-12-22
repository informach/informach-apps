# EdiSVG Desktop

## Aulas narradas

O projeto v29 aceita a prancheta com `production` v1. A prancheta guarda perfil visual, narrador, áudio final em MP3 ou WAV, palavras e fonemas em segundos, dez alvos de boca e as correções em quadros. Projetos anteriores continuam abrindo. Uma versão antiga do aplicativo não abre arquivos salvos em v29.

Na animação vinculada, pare na sílaba e clique em **Boquinhas** na faixa de narração. Confira o trecho a 0,6×, escolha a duração em quadros e uma pose. **Automático** remove a correção desse intervalo. Pela ferramenta `edit_document`, use por exemplo `{"type":"lesson-mouth","from":24,"to":27,"pose":"MBP"}`. O fim é exclusivo. A correção substitui somente as trilhas de opacidade da boca.

Em diálogos, `production.guests` contém o ator de cada intervenção, o mapa de poses da boca e os intervalos em quadros, com início incluso e fim exclusivo. Um intervalo só pode ter uma pessoa falando. As bocas dos demais ficam em repouso. A ferramenta de boca identifica quem fala no quadro atual e reaplica as correções sobre o áudio montado.

A pose de palma usa o pivô do ombro e a mão de perfil quando o desenho traz as duas camadas de palma. Preserve os pivôs do rig nas edições. As versões anteriores sem essa camada mantêm o gesto anterior. A mixagem dos sons é feita na receita antes da importação. Se deslocar uma batida no tempo, remonte o áudio e o gesto pela receita.

Em **Gesto e enquadramento**, informe o identificador do ator e escolha a pose ou enquadre um retângulo do mundo em Full HD. Os comandos equivalentes são `lesson-gesture` e `lesson-shot`. O editor preserva os valores amostrados nos quadros inteiros fora do intervalo. As peças precisam ter os nomes do rig e o grupo Câmera precisa usar o pivô central.

O MP4 no desktop inclui a voz vinculada à animação selecionada e precisa do FFmpeg configurado. Outras referências de prévia e o WebM continuam sem áudio no vídeo. Para EdiAula, acompanhe a mídia com o manifesto descrito em `packages/edi-link/src/lesson.ts`.

Aplicativo Electron baseado em `edisvg.pen`, com `main`, `preload`, `renderer` e `shared`. O canvas e os painéis existentes permanecem em JavaScript; interfaces novas, como o painel de pranchetas, usam React/TypeScript integrado sem reescrita visual integral.

## Menus da barra superior

**Arquivo**, **Editar** (Desfazer, Refazer), **Objeto**, **Animação** e **Exibir** abrem um menu suspenso sob o botão (por exemplo Objeto › Excluir seleção); o clique direito num objeto abre o menu Objeto no ponteiro. Um comando indisponível aparece apagado e diz o motivo ao passar o mouse. Esc, um clique fora ou o mesmo botão fecham o menu; com um menu aberto, apontar para outro ou usar ← → passa para ele. Os comandos vêm do mesmo catálogo da paleta (`commandCatalog.ts`); o menu está em `menu-popover.ts`. A paleta (Ctrl/Cmd+K) continua sendo a busca em todos os comandos.

A barra de menu nativa do Electron fica escondida (`win.setMenuBarVisibility(false)` em `src/main/index.js`), para não haver um segundo Arquivo nem um segundo Desfazer/Refazer. O menu nativo continua definido só pelos atalhos (Ctrl+N/O/S/I/W, Ctrl+Shift+P/N, copiar e colar, zoom), que o renderer não trata sozinho.

## Várias janelas (uma aula por janela)

O EdiSVG abre quantas janelas forem precisas, até 8, para editar várias aulas ao mesmo tempo: o pipeline de uma roda enquanto outra é editada, e as exportações e os renders das animações vinculadas de cada janela correm em paralelo. Cada janela é um processo próprio, com a sua assistente e os seus pipelines, sobre o mesmo perfil (`%APPDATA%\edisvg`). As receitas, os guias de estilo e as fontes padrão continuam valendo para todas.

- **Abrir outra:** Arquivo › **Nova janela** (Ctrl+Shift+N). No app instalado, abrir o EdiSVG de novo (atalho, Hub) também abre outra janela; no modo de trabalho (`pnpm edi:work edisvg`) a nova janela sai do menu. Com o diálogo de Pipelines aberto (ele cobre o menu e não fecha enquanto um pipeline roda), o botão **Nova janela** no topo do diálogo abre outra janela para rodar outro pipeline ao mesmo tempo.
- **Um projeto, uma janela:** abrir (Abrir projeto…, duplo clique no `.edisvg`) ou "Salvar como" num projeto que já está aberto em outra janela não abre uma segunda cópia: a janela dona dele vem para a frente.
- **Pedidos do EdiAula** ("Nova animação do EdiSVG", "Editar no EdiSVG"): vão para a janela que tem o projeto daquela aula aberto; senão, para uma janela vazia (sem arquivo e sem edição); senão, o EdiSVG abre uma janela nova para o pedido. O EdiAula não mudou.
- **Recuperação e fila de renders por janela:** a janela 1 mantém os arquivos de antes (`recovery-v1.json`, `fila-de-renders.json`); a janela *n* usa `recovery-v1-janela-n.json` e `fila-de-renders-janela-n.json`. A fila de uma janela que fechou com renders pendentes é adotada pela próxima que abrir.
- **Claude Code e Codex de fora do app** ("Conectar") falam com a janela 1, na porta 47322. As outras janelas usam uma porta que o sistema dá, para a assistente e os pipelines delas. Se a 47322 estiver ocupada, a janela 1 também usa uma porta do sistema.

Como funciona (`src/main/instances.ts`):
- **Registro das janelas:** a pasta `janelas\` do perfil tem um arquivo por janela (`<n>.json`: processo, projeto aberto, se está vazia). O número de uma janela que caiu fica livre de novo.
- **Perfil do navegador:** a janela *n* tem o seu (`janelas\sessao-n`, localStorage e cache), porque o Chromium o trava para um processo. Ela leva junto o `Local State` da janela 1, onde fica a chave com que a licença da suíte foi selada.
- **Pedidos:** a janela pega o pedido renomeando `pedidos\<id>.json` para `<id>.janela-n`. Um pedido pego por uma janela que caiu volta para a fila (`linkRequests.ts`).
- **Manifesto dos renders** (`vinculos.json`): é gravado sob uma trava entre processos (`proper-lockfile`). Um `.part.webm` só é apagado depois de 10 min parado, porque pode ser de um render de outra janela (`linkRender.ts`).
- **Pastas temporárias e pacotes de aula** dos pipelines: são por janela (`edisvg-lesson-screen-janela-n`, `pipeline-lessons-janela-n`).
- **Suíte (`packages/edi-desktop`):**
  - cada janela tem a sua trava de runtime (`edisvg.janela-n.runtime`);
  - o instalador do Hub espera todas as janelas fecharem;
  - só a janela 1 procura atualizações;
  - uma atualização baixada não é instalada enquanto houver outra janela aberta.
- **Modo de trabalho:** o `edi:work` mantém a licença enquanto houver janela aberta, e não só até a primeira janela fechar.

## Exportar uma animação para um aplicativo web

Em Exportar, escolha **Animação para web**, a prancheta com o desenho e a animação ou máquina
inicial. O arquivo `.edi-animation.json` contém a arte declarativa e uma reserva PNG transparente
gerada pelo mesmo renderer. Uma prancheta com máquina de estados preserva a máquina; não é
convertida silenciosamente em um clipe. Os controles públicos usam os nomes do projeto.

O Sistema Zero recebe esse único arquivo no Admin após integrar a migração correspondente.
Outros aplicativos podem usar **Baixar player para outro aplicativo** no mesmo diálogo: o ZIP
inclui JavaScript independente, tipos, exemplos para JavaScript e React e licenças. O player é
instalado uma vez por aplicativo, sem Electron, conta ou serviço do editor. O formato não é
exclusivo do Sistema Zero e não está publicado no npm. O projeto `.edisvg` continua sendo o
arquivo editável; guarde-o para futuras revisões.

## Pipelines (receitas)

Uma receita guarda um trabalho que se repete: o tipo, as instruções para o assistente e o guia de
estilo em imagem, de onde saem as cores e as fontes (veja "Guia de estilo em imagem", abaixo). Ao
rodar, você escolhe só o que muda naquela vez: os arquivos e o roteiro do trecho (o guia também
pode mudar só daquela vez).
Abra por **Arquivo → Pipelines…** (Ctrl+Shift+P), pelo botão **▶ Pipelines** da barra lateral ou
pela paleta de comandos.

Três receitas vêm prontas. Elas podem ser editadas ("Voltar ao original" desfaz a edição),
duplicadas ou excluídas e restauradas. **+ Nova receita** cria uma do zero (até 100 receitas).
Uma receita da pessoa não volta depois de excluída, então o botão pede um segundo clique
("Excluir de vez?").

- **Cena animada do jogo**
  - Recebe um projeto do Estúdio, o áudio da aula inteira (um arquivo, ou o pacote da aula do
    EdiAula) e o roteiro só desta cena.
  - Importa as imagens (como em "Importar um projeto do Estúdio", abaixo), acha o trecho no áudio
    e o tempo de cada frase, e abre uma animação do tamanho do trecho, com a narração tocando
    junto.
- **Demonstração passo a passo**
  - Recebe o áudio, o vídeo da tela e o roteiro. Com o pacote da aula, o vídeo não é pedido: a
    tela vem do pacote, já no trecho do roteiro (veja abaixo). Um vídeo escolhido à parte começa
    junto com o trecho.
  - Cria uma prancheta do tamanho do vídeo, a camada transparente, com o vídeo por baixo na
    prévia. Ele toca e para com a animação, e nunca entra na exportação.
  - Cria os elementos prontos (seta, balão, destaque e clique) nas cores do guia de estilo.
  - Pede o rascunho ao assistente. Ele recebe a narração, os cliques gravados e até quatro quadros
    do vídeo para olhar:
    - **Pacote da aula, ou gravação do EdiAula:** os dados do cursor da tomada dão os cliques
      reais, já na escala do vídeo e no quadro da animação.
    - **Outro vídeo:** o assistente decide pelos quadros.
- **Aula teórica com a apresentadora**
  - Para a aula sem jogo e sem tela gravada: uma apresentação em movimento, de tela inteira, com
    espaço para a professora. Recebe só o MP4 dela, gravado em fundo verde (a voz dela é a
    narração), e o roteiro.
  - O espaço dela muda ao longo da explicação, como planos de câmera. Ela entra depois no EdiAula,
    por cima da animação. Veja "Aula teórica com a apresentadora", abaixo.

**O pacote da aula.** "Escolher aula…" pede o ZIP que o EdiAula gera em **Arquivo › Empacotar a
aula**: o arquivo que chega de quem gravou. O `.ediaula` solto não é aceito. Do pacote saem só os
arquivos que a execução usa (`src/main/lessonPackage.ts`):
- a narração que soa na linha do tempo, com a transcrição quando o pacote traz uma;
- as gravações de tela com os dados do cursor.

Ficam de fora o som da página das tomadas guiadas, que não é fala, e o que não está na linha do
tempo. O leitor do ZIP é o mesmo do EdiAula (`@informach/edi-desktop/zip-read`) e aceita o pacote
guardado como o EdiAula grava ou comprimido de novo por outro programa. Um nome que sai de
`media/` nunca é escrito. A pasta fica em `pipeline-lessons` no perfil do EdiSVG, uma por
caminho, tamanho e data do ZIP: rodar de novo com o mesmo pacote não extrai outra vez, e ficam
só as três mais recentes.
- **A narração sem transcrição** (o pacote não leva as do EdiAula, por exemplo) é transcrita na hora
  com o motor e os modelos do EdiAula, arquivo por arquivo, e a transcrição fica no cache do EdiAula
  para a próxima vez.
- **A tela do trecho** é montada pelo FFmpeg da suíte a partir da linha do tempo da aula
  (`lessonScreen` e `stretchVideoArgs` em `src/main/pipelineVideo.ts`):
  - cada corte vem da sua tomada, a partir do segundo certo e na velocidade do clipe;
  - onde duas gravações se sobrepõem, vale a faixa de cima;
  - onde não há gravação, fica preto;
  - uma gravação de outro tamanho entra com tarja.
  Os cliques de cada tomada vão para o tempo e a escala do vídeo montado. Ele vale só para aquela
  execução (pasta temporária, trocado na próxima).

**O roteiro.** Texto entre [colchetes] é anotação, como no "Na tela" do EdiAula (o que acontece
na tela, uma indicação): fica fora da busca no áudio e das frases da narração. Um colchete aberto
sem fechar conta como texto. Um roteiro só de anotações não roda.

**O roteiro que vem com a aula.** Com o pacote da aula, o roteiro não é colado. O EdiSVG lê a
aula sem extrair o pacote (`packageLesson` em `src/main/lessonPackage.ts`): o id dela e o
roteiro que o EdiAula guarda. Depois mostra as frases da seção da aula (`src/shared/lessonScript.ts`):
- Cada frase falada é uma linha. Você desmarca as que não entram nesta animação.
- As indicações "Na tela" aparecem entre as frases. Elas entram como anotação antes da primeira
  frase marcada depois delas.
- **Escrever à mão** troca a lista pela caixa de texto, já com as frases marcadas.
- Uma aula sem roteiro com falas, ou um arquivo de áudio, volta à caixa de texto.

As frases são as mesmas que o pipeline procura no áudio: com o roteiro real do desafio do dia 1
(Parte 6), saem as 24 frases da demonstração rodada antes, na mesma ordem.

**Uma aula, vários trechos.** Uma seção pode misturar os dois tipos: uma cena em tela inteira
num trecho e demonstrações sobre a tela em outros. Cada execução com o pacote da aula grava, na
prancheta em que trabalhou, o trecho que a animação dela é (`src/shared/lessonClips.ts`, projeto
v26):
- o que fica gravado: a animação, o tipo (cena ou demonstração), o id da aula, a seção, os
  segundos da aula e as frases;
- na próxima execução da mesma aula, as frases já animadas aparecem com "Já animada:" e o tipo,
  e começam desmarcadas: a lista abre com o trecho que falta;
- duplicar a prancheta não leva os trechos, e apagar a animação apaga o dela.

**A aula direto do arquivo.** Além do pacote ZIP, "Escolher aula…" aceita o próprio arquivo da
aula (`.ediaula`). As mídias dele já estão neste computador, então nada é extraído, e a aula é
lida como está (`lessonOf` em `src/main/pipelineEngine.ts`, `packageLesson` em
`src/main/lessonPackage.ts`).

**As cores e as fontes.** Não se escolhem na tela: saem do guia de estilo. A ordem das cores segue
o uso das receitas: a clara de cards e balões primeiro, a tinta dos textos em seguida e a de
destaque por último (a seta). As fontes de título e de corpo são famílias que vêm com o EdiAula
(as mesmas das legendas e anotações das aulas, todas SIL Open Font License 1.1). Sem guia, a
execução usa as cores guardadas na receita e Baloo 2 no título e Nunito no corpo. A etapa
**Incorporar as fontes de título e corpo** põe no projeto, como fontes incorporadas com o aviso de
licença, o título em negrito (700) e o corpo em regular (400) e negrito (700), no peso mais perto
que a família tiver (a Bebas Neue, por exemplo, só tem 400). Assim a animação sai igual em qualquer
computador e em toda exportação. O assistente recebe os recursos e aplica a fonte em cada texto que
cria; o balão da demonstração já vem no negrito do corpo.
- O instalador do EdiSVG leva a pasta de fontes do EdiAula e a lista dela
  (`resources/fonts` e `fonts/fonts.json` ao lado do aplicativo), com o `LICENSES.txt`. Em
  desenvolvimento, as fontes são lidas de `apps/ediaula/resources`.
- A janela pede uma fonte só por família e peso da lista; o processo principal recusa o resto
  (`src/main/pipelineFonts.ts`).

**Como o trecho é achado.**
1. As palavras ditas vêm da narração do pacote da aula, nas faixas que soam: da transcrição que o
   pacote trouxer, ou transcritas na hora. Se for um arquivo de áudio, ele é transcrito na hora
   com o motor e os modelos do EdiAula. Uma transcrição já feita daquele arquivo é reaproveitada
   (no cache do EdiAula, pela chave de caminho, tamanho e data): a do EdiAula, para um arquivo de
   áudio; a de uma execução anterior, para a narração de um pacote já extraído.
2. O roteiro é procurado pela janela da aula com mais palavras dele, e cada frase é alinhada só
   ali (`@informach/edi-speech/piece`).
3. Uma frase que não aparece no áudio para o pipeline, que diz qual é. Nenhum tempo é chutado.

**O rascunho pelo assistente (Cena animada do jogo).**
- Depois da narração, a paleta da Cena recebe as cores de texto (a primeira é a principal) e as
  oito cores mais usadas nas imagens. O seletor de cor já as oferece.
- O assistente, o Claude Code ou o Codex escolhido no painel Assistente, recebe numa conversa
  nova um pedido montado pelo pipeline (`pipelines/prompt.ts`):
  - as instruções da receita;
  - a prancheta e a animação onde trabalhar;
  - cada frase com o quadro de início e de fim;
  - as pranchetas das imagens, que podem entrar como componentes;
  - as cores e as regras de trabalho.
- Ele anima pelas ferramentas do EdiSVG e termina dizendo o que acontece em cada frase. Essa
  resposta vai para o relatório do pipeline.
- Uma cena com muitas frases leva vários minutos. O modelo pode pensar por 3 minutos e levar 1 a 2
  para escrever uma edição grande, sem texto e sem ferramenta nesse meio-tempo. Por isso a etapa
  não mostra porcentagem. Ela diz o que o assistente está fazendo, quantas alterações já fez e há
  quanto tempo roda, por exemplo "Assistente: Escrevendo as alterações (13 KB) · 2 alterações ·
  6:12". O painel Assistente mostra a mesma atividade e o tempo dela ("Pensando… 2:14"). Os dados
  vêm do evento `activity` do `@informach/edi-desktop` (`src/main/engines.js`).
- **O rascunho é feito em partes**, cada uma numa conversa nova e curta (`draftParts` em
  `pipelines/runner.ts`):
  - na aula teórica, primeiro o fundo e depois um corte por vez (um corte com mais de 8 frases
    vira mais de uma parte);
  - nas outras receitas, de 6 em 6 frases.
  - Antes, o rascunho inteiro era uma conversa só. Em 19 e 20/11/2026 ela levava de 25 a 40
    minutos, chegava a 300–440 mil tokens de contexto e às vezes passava do prazo.
  - Cada parte recebe o pedido inteiro, mas só as frases dela por extenso; as outras vão
    resumidas. Ela fica sabendo quais partes já foram feitas e que não deve mexer nelas.
  - A etapa mostra em que parte está, por exemplo "Parte 3 de 8 · Corte 2 · Assistente: …".
- **As animações vão no comando curto `keys`** (`@informach/edi-motion`): um comando por objeto,
  com todas as trilhas, como `{type:'keys', animationId, targetId, tracks:{opacity:[[0,0],[12,100,'ease-out']]}}`.
  - Era um `set-key` por chave: 2.200 comandos e 555 mil caracteres numa só execução.
  - O texto que o modelo escreve era o que mais gastava tempo e contexto.
  - O guia do editor e o pedido do pipeline mandam usar o `keys`. Ele aceita as curvas `ease`,
    `ease-in`, `ease-out`, `ease-in-out` e `back-out` pelo nome.
- **A opacidade vai de 0 a 100** em toda trilha, chave e pose; 100 é totalmente visível.
  - No primeiro dia do `keys`, o exemplo do guia mostrava `opacity:[[0,0],[12,1]]`. O
    assistente gravou aulas inteiras assim, e tudo o que entrava com fade parava em 1%. Na
    reprodução só apareciam o fundo e a apresentadora. Na "Parte 3" da aula 4 de "Transformando
    o vilão em aliado", eram 321 de 453 trilhas.
  - **Correção na entrada:** no `keys`, uma trilha de opacidade com todos os valores entre 0 e 1
    (nem todos 0) é lida como fração e multiplicada por 100 (`onUnitOpacityScale` no
    `@informach/edi-motion`).
  - **Correção nos arquivos (projeto v28):** um arquivo v27 com trilhas assim é corrigido ao
    abrir, uma vez só. Arquivos v28 e anteriores ao v27 não passam por isso. O primeiro
    salvamento sobre o original guarda antes o backup `.v27.<uuid>.bak`, como em toda migração
    (`percentOpacity` em `src/shared/project.ts`).
  - O desenho não mudou. Canvas, Testar, HTML/React, vídeo, SVG animado e Lottie já dividiam a
    opacidade por 100 do mesmo jeito.
- **Prazos:**
  - cada pedido do pipeline (uma parte, os planos ou a leitura do guia) tem 40 minutos;
  - uma mensagem do painel tem 20;
  - o Claude Code dá sinal mais ou menos a cada segundo enquanto trabalha, então 5 minutos sem
    sinal significam que travou, e ele é encerrado antes do prazo;
  - uma chamada de ferramenta espera o editor por 1 minuto. Se passar disso, o assistente ouve
    que a edição pode ter sido aplicada e que deve conferir antes de repetir.
- **Pedido longo demais:** o pedido do pipeline vai inteiro. Acima de 32 mil caracteres, a etapa
  para dizendo isso. Antes, o começo era cortado sem aviso.
- **Quando uma parte falha:**
  - Se o assistente não estiver conectado, for interrompido, terminar por erro (prazo, silêncio,
    falha do cliente) ou não fizer nenhuma edição, o pipeline para nessa parte e diz por quê.
  - O que essa parte tinha feito é desfeito. As partes anteriores continuam no projeto.
- **Continuar de onde parou:** depois de uma parada, o diálogo mostra esse botão e onde a
  execução parou, por exemplo "Pedir o rascunho… (parte 3 de 8)".
  - Ele não refaz as etapas prontas nem as partes prontas.
  - Usa os mesmos arquivos e roteiro, na prancheta e na animação da execução.
  - "Rodar pipeline" continua começando do zero.
  - **Onde fica o progresso:** fica na memória da janela, então sobrevive a fechar o diálogo.
    Uma cópia sem mídia fica no perfil, em `pipeline-runs/<id do projeto>.json`
    (`src/main/pipelineRuns.ts`).
  - **Depois de reabrir o EdiSVG:** com o projeto salvo, dá para continuar se a parada foi no
    rascunho. As etapas antes dele usam arquivos e mídia que só existem enquanto a janela está
    aberta.
  - O registro é apagado quando a execução termina. Se a prancheta ou a animação da execução não
    existir mais, ele é descartado e o pipeline pede para rodar de novo.
- A execução inteira, até onde chegou, é **um passo de desfazer**: um Ctrl+Z volta o projeto ao
  que era antes de rodar. Uma execução continuada é outro passo. Cada edição da execução é juntada à marca no próprio `commit`, antes dos
  limites do histórico, e a marca nunca é descartada por eles (`history.js`).
- Enquanto roda, nada mais mexe no projeto: o pipeline não começa com o assistente respondendo;
  desfazer, refazer, importar, abrir e criar projeto esperam; e o painel não fecha (a parada é
  por Cancelar).

**Exportar para a aula.** Ao exportar em vídeo a animação de uma narração, o nome sugerido traz
onde o trecho começa na aula, por exemplo "Narração · Cena animada do jogo (começa em 2m15,7s)", com décimos para não perder a sincronia.
Assim fica fácil pôr o vídeo no EdiAula sobre a narração original. O vídeo sai sem som.

Para a demonstração, use **Camada transparente · WebM**.
- A janela desenha a animação como sequência PNG com transparência.
- O processo principal codifica em VP9 com alfa (`yuva420p`), com o FFmpeg da suíte.
- O arquivo vai numa faixa acima do vídeo no EdiAula, que já reconhece vídeo com transparência.

**A narração na prévia.** Uma barra acima da linha do tempo mostra as frases do trecho sobre a
forma de onda, com a frase atual acesa. Clicar numa frase leva a agulha até ela. O áudio toca com
a animação e para com ela.

A narração e o vídeo da demonstração são só referência: não entram no projeto nem nas
exportações. O áudio do trecho é cortado do arquivo ou mixado das vozes da aula, num WAV mono
pequeno. Cada execução tem os seus: a narração fica com a animação dela, e o vídeo com a
prancheta dele. Assim, várias execuções no mesmo projeto (uma cena e duas demonstrações, por
exemplo) mantêm cada uma a sua. Eles continuam depois de desfazer e refazer.

Ficam guardados neste computador, pelo id do projeto, em `pipeline-references` no perfil do
EdiSVG (`src/main/pipelineReferences.ts`), um arquivo por animação ou prancheta:
- Fechar o projeto e abrir de novo traz cada narração com a sua animação e cada vídeo por baixo
  da sua prancheta, se elas ainda estiverem no projeto.
- Ficam os 12 projetos abertos ou rodados por último, e em cada um as 24 execuções mais recentes
  de cada tipo. O formato de antes (uma narração e um vídeo por projeto) ainda é lido.
- Em outro computador, o projeto abre sem eles: é preciso rodar a receita de novo.

**Onde fica cada coisa.**
- As receitas ficam em `userData/pipelines.json`. Se parte do arquivo não for lida (uma receita
  de uma versão mais nova, uma edição à mão), só essa parte fica de fora, e uma cópia do arquivo
  inteiro fica ao lado, em `pipelines.json.bak`, antes da próxima gravação.
- O FFmpeg só recebe arquivos deste computador (`-protocol_whitelist file,pipe`). Um caminho de
  dentro de uma aula que aponte para a internet ou para uma pasta de rede é ignorado.
- Um arquivo escolhido para o pipeline fica só no processo principal, que dá à janela um token.
  Assim, as etapas pesadas só abrem o que a pessoa escolheu.

Plano e decisões: [pipelines no EdiSVG](../../docs/propostas/edisvg-pipelines-2026-11-08/plano.md).

**Guia de estilo em imagem (PNG, JPEG ou WebP).**
- Na receita, **Guia de estilo › Carregar guia de estilo…** escolhe uma imagem com o guia das
  aulas (paleta, tipografia, componentes, regras). Na execução, **Guia de estilo desta vez** vem
  com o da receita e pode ser trocado ou tirado só daquela vez.
- A imagem fica no perfil do EdiSVG, em `pipeline-guides/<id>.img`, com o id tirado do conteúdo.
  A receita guarda só o id e o nome do arquivo. Um guia que nenhuma receita usa mais sai um dia
  depois da última vez que foi escolhido (`src/main/pipelineGuides.ts`). O limite é 40 MB.
- **Ler as cores e as fontes do guia de estilo** é a primeira etapa de uma execução com guia. O
  assistente recebe o guia e responde só um JSON: as cores de texto, na ordem acima, e as fontes de
  título e corpo, escolhidas entre as que vêm com o EdiSVG (`guideStyleRequest` e
  `parseGuideStyle` em `src/renderer/src/pipelines/prompt.ts`). Uma fonte fora dessa lista para a
  execução com uma mensagem. O que foi lido fica ao lado da imagem (`pipeline-guides/<id>.json`),
  então as próximas execuções com o mesmo guia não perguntam de novo. Paleta, fontes e elementos
  prontos usam essas cores e fontes.
- No pedido do rascunho, o guia vai antes de tudo e o assistente é instruído a segui-lo. Quando o
  guia e as instruções discordarem, vale o guia. O guia escolhido no painel Assistente (Zero Kids)
  não vai junto, para os dois não se contradizerem.
- Um guia alto, como o de 3200×6818, enviado inteiro seria reduzido pelo assistente até as letras
  sumirem. Por isso ele vai em faixas horizontais de cima para baixo, cada uma com até ~1,15
  megapixel e 1568 px, que o assistente lê sem reduzir, e repetindo um pouco da anterior
  (`cutGuide` em `src/renderer/src/pipelines/guideImage.ts`). Uma mensagem leva até 4 imagens: a
  Cena usa até 4 partes; a Demonstração usa até 2 e deixa 2 para os quadros do vídeo.

**Aviso no celular ao terminar (pessoal, ntfy).**
- É uma configuração deste computador, não um recurso da suíte. Sem ela, nada sai do computador.
- Com a variável de ambiente `EDISVG_NTFY_TOPIC` (letras, números, `-` e `_`), o fim de cada
  execução vai para o [ntfy](https://ntfy.sh). Assine o mesmo tópico no app do ntfy no celular.
- O aviso diz se o pipeline ficou pronto ou parou, o nome da receita e quanto tempo levou. Não
  leva nome nem caminho de arquivo.
- Execução interrompida pela própria pessoa não gera aviso.
- `EDISVG_NTFY_SERVER` troca o servidor; só aceita https, ou http em `localhost`.
- O tópico funciona como senha: quem souber o nome lê as mensagens. Use um nome difícil de
  adivinhar.
- Código em `src/main/pipelineNotify.ts`. Se o envio falhar, o erro fica só no log e o pipeline
  segue igual.

**Testes.**
- Unitários: o modelo e o executor.
- e2e: o painel no editor compilado, com a ponte falsa.
- `test:media-native`: o corte e a mixagem com o FFmpeg da suíte.
- Jornada nativa (`scripts/native-pipeline-journey.mts`): a receita da Cena com uma aula do
  EdiAula no Electron. Com `EDISVG_PIPELINE_WHISPER=1`, também um áudio transcrito.

### Aula teórica com a apresentadora

A receita `presenter-talk` (19/11/2026). Não usa projeto do Estúdio nem vídeo de tela, nem o
pacote da aula: só o MP4 da professora, gravado em fundo verde, e o roteiro. A ordem das etapas:

1. **Ouvir o vídeo.** A voz dela é a narração. O vídeo é transcrito como um áudio e o roteiro é
   achado nele, frase por frase.
2. **Preparar o vídeo** (`pipelinePresenter` em `src/main/pipelineEngine.ts`):
   - seis quadros pequenos do trecho dão a cor do fundo (a mediana das laterais e do alto, que
     precisa ser verde ou azul) e onde ela está no quadro, com uma margem (`src/main/presenterKey.ts`);
   - o trecho sem o fundo vira um WebM com alfa (`chromakey` do FFmpeg, 540p) para a prévia;
   - abre uma prancheta 1920×1080, o quadro da aula no EdiAula.

   Um fundo que não é de cor lisa para a execução com uma mensagem.
3. **Escolher os planos.** O assistente responde só um JSON com uma posição por frase. São os
   planos aprovados na primeira aula feita com a receita (veja "O padrão aprovado", abaixo), em
   `PRESENTER_PLACEMENTS` (`src/shared/presenterFraming.ts`):
   - **Médio à direita / à esquerda** (escala 1,8, da cintura para cima): o plano padrão.
   - **Médio curto à direita / à esquerda** (escala 2,3, do peito para cima): fala direta com quem
     assiste (cumprimento, apresentação, pergunta, pedido).

   Ela nunca fica no centro, e o topo do vídeo fica no topo da tela. Plano inteiro e americano
   não existem. O lado troca com o assunto, e dois cortes seguidos do mesmo lado trocam o plano.
   Cada troca é um corte no meio da pausa entre as frases, e um plano de menos de 3 s continua
   no anterior (`planShots`).
4. **O palco.** O pipeline monta, do fundo para a frente (`addPresenterStage` em `app.js`):
   - **"Apresentadora (espaço)":** um retângulo sem pintura, do tamanho do vídeo dela na escala 1,
     travado, com uma chave `hold` de posição e escala por plano. Não aparece em nenhuma
     exportação. Na prévia, o vídeo dela sem o fundo fica por cima da arte e acompanha essa camada
     quadro a quadro (`src/renderer/src/pipelines/reference.ts`). Destravar e mover a camada, ou
     as chaves dela, muda a prévia junto. O vídeo fica guardado com o projeto.
   - **"Fundo":** um retângulo da tela inteira na tinta da paleta (a segunda cor).
   - **"Fundo · luz atrás da apresentadora":** um círculo de raio 520 com gradiente radial do
     destaque (a última cor: 42% no meio, 16% a 55%, transparente na borda). Ele acompanha cada
     corte, atrás dela (`light` de cada plano).
   - **As guias:** x 84, 960 e 1836; y 92 e 1008 (`LECTURE_GUIDES`).
5. **O rascunho.** O assistente desenha o resto do fundo e o conteúdo. Para cada corte, ele recebe
   a coluna do conteúdo: com ela à direita, x 84–960, centro em x 522; com ela à esquerda,
   x 960–1836, centro em x 1398; na altura, y 92–1008, centro em y 550 (`contentColumn`). Recebe
   também as regras de layout aprovadas (`presenterSection` em `prompt.ts`):
   - cada momento da fala é um bloco centralizado na coluna, na largura e na altura, e não
     espalhado por linhas de terços;
   - um momento por vez;
   - grupos "F<frase> · <assunto>" e "Corte <n> · conteúdo";
   - largura estimada do texto, e a letra diminui se não couber;
   - folga de 24 px dentro das formas, e nenhuma forma por cima de texto;
   - listas de até 3 itens;
   - peças da frente criadas por último;
   - stroke "none" explícito em toda forma nova, porque o EdiSVG põe um contorno verde-água
     (#4fe3c1) em caminhos novos.

   Se ela fica longe do meio do próprio vídeo e entra na coluna, o relatório avisa.

**O padrão aprovado.** Os planos, o palco, as colunas e o estilo da receita pronta saíram da
primeira aula feita com ela ("Transformando o vilão em aliado", aula 1, parte 1, 19/11/2026). A
pessoa ajustou a aula com a assistente até ficar como queria:
- tirar os contornos verdes;
- pôr na frente as peças que estavam atrás;
- trocar plano inteiro e americano por médio e médio curto, montados no EdiSVG;
- tirar textos de trás dela e de baixo de ícones;
- centralizar o conteúdo entre a borda e ela, depois entre as guias, na largura e na altura,
  depois de descartar a regra dos terços.

Os números foram lidos do projeto salvo. O estilo da receita pronta descreve o visual dessa aula,
e a paleta padrão é a do guia dela: o fundo marinho, os três brilhos radiais que derivam devagar
(azul, violeta e verde), a textura de pixels a 7%, as estrelinhas, a tipografia e as curvas de
entrada. Esse estilo pode ser editado na receita; as regras de layout e o palco são do código.

**No EdiAula.** O relatório da execução lista os planos em segundos do vídeo dela, com a posição e
os números (por exemplo, `0:16.2–0:22.5 do vídeo: Médio à esquerda (x 0.229, y 0.9, escala 1.8)`).
É a posição que se dá ao clipe da apresentadora em cada trecho, cortando o clipe nas trocas. A
animação entra como fundo e o vídeo dela por cima, com o fundo removido pelo EdiAula. Levar os
planos ao EdiAula sozinhos ainda não existe.

**Testes.** Unitários dos planos (os números conferidos com os da aula aprovada), das colunas, da
leitura do fundo e da execução inteira com a ponte falsa; e2e no editor compilado (o palco, as
guias, as chaves e o vídeo no lugar nos dois planos). A remoção do fundo foi conferida com o
FFmpeg num vídeo sintético: o fundo sai com alfa 0 e ela fica opaca.

## Animações vinculadas a uma aula do EdiAula

Uma animação pode ser um clipe de uma aula do EdiAula, como uma composição do After Effects no
Premiere: o EdiAula pede a animação, abre ela aqui, e cada salvar no EdiSVG atualiza o clipe lá.
O EdiSVG continua inteiro sozinho (abrir, pipelines, exportar), e uma animação sem vínculo nunca
renderiza ao salvar. O contrato fica em `packages/edi-link`.

**Os pedidos de outra ferramenta** (`src/main/linkRequests.ts`):
- **Onde chegam:** `pedidos/` no perfil do EdiSVG, um arquivo por pedido, gravado inteiro.
- **Quando são lidos:** ao abrir o EdiSVG, e depois pela vigia da pasta (`fs.watch`, sem
  sondagem). O EdiSVG vem para a frente quando chega um.
- **Quando a janela atende:** um por vez, quando nada está no caminho (outro diálogo, um
  pipeline rodando, o assistente escrevendo). Se algo estiver, ela tenta de novo logo depois.
- **Os tipos:**
  - `create`: prancheta do tamanho da aula e animação da duração do trecho, salvas no projeto
    da aula;
  - `link`: vincula uma animação que já existe;
  - `open`: abre a animação para editar.
- **O projeto:**
  - o do pedido é aberto, ou criado no caminho na primeira vez (`openLinked` em
    `src/main/projectFiles.js`);
  - outro projeto com alterações pergunta antes;
  - o projeto em branco do EdiSVG recém-aberto dá lugar sem perguntar;
  - até a janela assumir o projeto novo, uma alteração atrasada do anterior é deixada de fora.
- **Linha de comando:** `EdiSVG.exe <arquivo.edisvg>` (ou "Abrir com") abre o arquivo, também
  com o EdiSVG já aberto.

**O render ao salvar** (`src/renderer/src/links/renderLinks.ts`, `src/main/linkQueue.ts`,
`src/main/linkRender.ts`):
- **Onde ficam:**
  - os renders vão para a pasta `<projeto> · renders`, ao lado do projeto;
  - `vinculos.json` lista cada animação vinculada: a prancheta, o nome, a aula dela e o render
    atual;
  - o manifesto é gravado depois do vídeo.
- **Quando renderiza:** depois de cada salvar, e ao abrir um projeto. Uma animação renderiza só
  quando o hash do documento compilado dela mudou (com tamanho, FPS e quadros). Salvar sem mexer
  nela não renderiza nada.
- **Como desenha:** quadro a quadro pelo mesmo desenhista das exportações, com fundo
  transparente, e direto para o FFmpeg da suíte (VP9 com alfa, WebM), sem precisar caber na
  memória.
- **Em fila, sem travar o trabalho:** cada salvar de um projeto vinculado entra numa fila de
  renders, que desenha um projeto por vez a partir do arquivo salvo, em segundo plano. Dá para
  abrir o projeto da próxima aula (ou fechar o atual) enquanto os renders das anteriores
  continuam. O andamento fica ao lado do nome do arquivo ("Renderizando para a aula · quadro x de
  y · +2 na fila"); clicar nele abre a lista da fila, onde um projeto pode ser parado ou tirado
  da fila. Salvar de novo um projeto que já está na fila mantém o lugar dele; se ele estiver
  renderizando, o render recomeça com o arquivo novo.
- **Ao fechar o EdiSVG:** a fila fica no perfil (`fila-de-renders.json`) e continua quando o
  EdiSVG abrir de novo; o render pela metade é refeito, e o arquivo parcial dele é apagado.
- **O que conta é o arquivo salvo:** uma animação criada e ainda não salva fica com o aviso "não
  está no projeto salvo" até o próximo salvar.
- **Os arquivos:** o arquivo leva o hash no nome. Ficam o render atual e o anterior de cada
  animação; uma animação apagada fica com o aviso no manifesto, e o último render continua.

**Pipelines numa animação vinculada:**
- Abertos com uma animação vinculada ainda vazia escolhida (a que o EdiAula acabou de pedir),
  os pipelines já trazem a aula dela, direto do `.ediaula`.
- A narração da execução vai para essa animação, e o vínculo passa para a prancheta da
  execução. A prancheta vazia de antes sai, no mesmo passo de desfazer.
- O segundo da aula em que as palavras estão fica no vínculo, e o EdiAula põe o clipe ali.

## Importar SVG na prancheta aberta ou numa nova

**Arquivo → Importar SVG…** (Ctrl+I), o botão **↥ Importar SVG** ou arrastar um `.svg` para a
janela abrem a revisão da importação. Sem erros, ela oferece dois destinos:
- **Colocar na prancheta aberta:** a arte entra como um grupo no topo da prancheta aberta, com o
  nome escolhido, e fica selecionada. O `viewBox` do SVG vai para o centro da prancheta e é reduzido
  para caber em 90% dela, pela transformação do grupo, sem nunca aumentar. Os objetos guardam as
  próprias coordenadas e continuam editáveis um a um. Um Ctrl+Z desfaz tudo (operação `place` em
  `src/shared/artboards.ts`).
- **Importar nova prancheta:** a arte vira uma prancheta nova, do tamanho do `viewBox`.

As pranchetas e animações que já existem não mudam nos dois casos. SVG exportado do Illustrator
com o bloco `<style>` (classes `.cls-1`…), `data-name` ou `<tspan>` ainda é recusado pela revisão:
exporte com "Atributos de apresentação" ou converta as classes em atributos antes.

## Importar pranchetas de outro projeto (`.edisvg`)

Para pôr numa cena um personagem animado que está em outro arquivo, use **Arquivo → Importar
pranchetas de outro projeto…** ou o botão **↥ Importar pranchetas de outro projeto** na barra
lateral, e escolha o `.edisvg`. O outro arquivo só é lido.

- **O diálogo** lista as pranchetas dele, com tamanho, as animações que mexem nelas e as pranchetas
  que vêm junto por serem componentes delas. As que têm animação já vêm marcadas.
- **O que entra com cada prancheta:**
  - as pranchetas que ela mostra como componente;
  - as animações que mexem nela, só com as trilhas e a ordem de desenho dos objetos dela (uma
    animação que mexia também em outras pranchetas vem sem essas partes);
  - o rig, a lógica, o layout, as chaves de vértices e o áudio dela;
  - as imagens, fontes e sons que ela usa. Um recurso que o projeto já tem não se repete, porque o
    recurso é identificado pelo conteúdo.
- **Fica de fora:** o registro do trecho do EdiAula (`lessonClips`), que é do outro projeto.
- **Nomes e identificadores:** um nome que já existe ganha um número ("Acenar 2"). Um
  identificador que já existe neste projeto ganha outro, em todo lugar onde é citado. É o caso
  de projetos copiados do mesmo arquivo, ou feitos pelo assistente, que repetem ids como
  `artboard-main`. Nada do que já está no projeto muda, e importar a mesma prancheta duas vezes
  faz duas cópias independentes.
- **Limites:** 100 pranchetas e 100 animações por projeto. Uma importação que passaria disso é
  recusada inteira. Ctrl+Z desfaz a importação inteira.

Para o personagem entrar animado na cena, abra a prancheta da cena e use **Artboards › Reutilizar
outra prancheta como componente**, escolhendo a prancheta importada e, em **Animação da
instância**, a animação dela.

Código em `src/shared/projectImport.ts` (o comando `project-import` da transação) e
`src/renderer/src/boards-import-panel.tsx`. Testes em `src/shared/projectImport.test.ts` e
`tests/e2e/boards-import.test.ts`.

## Fontes do EdiSVG e fontes padrão do projeto (projeto v27)

O EdiSVG traz uma biblioteca de fontes: os TTF estáticos do EdiAula, os mesmos das legendas,
todos sob a SIL Open Font License 1.1. São Baloo 2 (400 a 800), Nunito (400 a 900), Plus Jakarta
Sans, Inter, Fredoka, Poppins, Montserrat e outras. O instalador copia a pasta
`apps/ediaula/resources/fonts` e o `fonts.json` para o lado do app. Cada face tem um id estável,
como `baloo-2-800` e `nunito-400`.

**No painel de texto.** "Fonte incorporada" mostra duas seções:
- **Do projeto:** as fontes que já estão no catálogo.
- **Do EdiSVG:** as da biblioteca que ainda não estão.

Ao escolher uma, a fonte entra no catálogo e vai para o texto na hora, junto com o conteúdo
digitado no painel. Tudo é um passo só de desfazer. Com vários textos selecionados, a fonte vai
para todos. A mesma fonte escolhida de novo é o mesmo recurso, porque o catálogo é endereçado
pelo conteúdo do arquivo e não guarda cópias.

O aviso da licença entra no recurso e pode ser lido em Recursos › clique direito na fonte › Ver aviso da licença (ou com `get_asset_notice`). Como a
OFL permite incorporar e redistribuir, as fontes da biblioteca não pedem a confirmação de direitos
que um arquivo importado pede.

Os botões **Título** e **Corpo** trocam o texto entre as duas fontes padrão do projeto. Os erros
aparecem embaixo do formulário.

**Fontes padrão.** Cada projeto pode ter duas fontes padrão, em `defaults.fonts`:
- `heading`: a de títulos e números;
- `body`: a dos textos de apoio.

Cada uma é um `assetId` de fonte do catálogo, ou `null`.

Um texto novo nasce com a fonte de título, seja feito pela ferramenta Texto ou pelo assistente.
A exceção é o texto criado já com uma família própria.

Uma fonte padrão não pode sair do catálogo enquanto for padrão.

Arquivo › **Fontes do projeto…** (também na paleta de comandos e no painel de texto) tem três
partes:
- **Fontes padrão deste projeto:** escolhe as duas e salva com desfazer.
- **Aplicar fontes padrão a todos os textos:** em todas as pranchetas, um texto de peso 600 ou
  mais recebe a fonte de título e os outros recebem a de corpo. Textos bloqueados ficam como
  estão. Serve para projetos antigos.
- **Para projetos novos:** a preferência fica em `%APPDATA%\edisvg\fontes-padrao.json`. Até a
  pessoa mudar, vale Baloo 2 ExtraBold (800) no título e Nunito Regular (400) no corpo.

Um projeto novo nasce com as fontes padrão no catálogo, cerca de 540 KB das duas fontes. Isso vale
para o **Novo**, para a primeira abertura e para o projeto que uma aula cria. O projeto continua
contando como "em branco": ele dá lugar a outro arquivo sem perguntar.

Sem a pasta de fontes (uma instalação quebrada), o projeto nasce sem padrão.

O catálogo inteiro tem limite de 12 MB. Cada peso da Baloo 2 tem cerca de 420 KB.

**Formato.** `defaults` é do projeto v27. Arquivos v1–v26 abrem como antes: migram sem padrão e o
backup é feito no primeiro salvamento. Um v26 que traga `defaults` é recusado.

As fontes da biblioteca são recursos de fonte comuns. Testar, HTML, React, SVG e os quadros de
vídeo, PNG e GIF as incorporam como qualquer fonte do catálogo.

**Pelo MCP.**
- `get_font_library` (paginada, sem bytes) lista id, família, peso, estilo, formato e licença, e
  o padrão para projetos novos.
- Em `edit_document`, `{type:'asset', operation:'add-library-font', fontId}` põe a fonte no
  catálogo. O resultado traz `libraryFonts: [{fontId, assetId}]`, e repetir o comando não
  duplica a fonte.
- `set-font` aceita `libraryFontId` no lugar de `assetId`, na mesma transação.
- `{type:'fonts', operation:'set-defaults', heading?, body?}` muda o padrão do projeto.
  `headingLibraryFontId` e `bodyLibraryFontId` aceitam fontes da biblioteca.
- `{type:'fonts', operation:'apply-defaults', role:'auto'|'heading'|'body', targetIds?}` aplica o
  padrão.
- `get_overview` devolve `fontDefaults`.

O editor carrega os bytes da fonte antes da transação e troca cada fonte da biblioteca por um
`asset put` seguido do comando com o `assetId`. A transação continua atômica e presa à revisão
inspecionada.

Código:
- `src/shared/fontLibrary.ts`: ids, ficha e resolução dos comandos;
- `src/shared/fontDefaults.ts`: padrão, comandos `fonts` e papel por peso;
- `src/main/fontLibrary.ts`: arquivos, preferência e projeto novo;
- `src/renderer/src/text-panel.tsx` e `src/renderer/src/fonts-panel.tsx`.

Testes:
- `src/main/fontLibrary.test.ts`, com as fontes reais: cobertura pt-BR sem faltas na Baloo 2 800
  e na Nunito 400, aviso OFL, migração v26 → v27 e projeto novo em branco;
- `tests/e2e/library-fonts.test.ts`: painel de texto com desfazer e refazer, diálogo, HTML
  exportado e quadro de vídeo desenhados com as fontes, e não com a fonte de fallback.

## Importar um projeto do Estúdio (`.szproject.json`)

Para montar motion das aulas com a arte dos jogos do Estúdio, use **Arquivo → Importar projeto
do Estúdio…** ou o botão **↥ Importar projeto do Estúdio** na barra lateral, ou arraste o
`.szproject.json` para a tela. Funciona com projetos no formato 2, com a extensão game-2d.

O que é criado:
- **Uma prancheta por imagem SVG** do projeto, inclusive as que o jogo não usa. Num projeto como "A
  Chave do Farol", entram cenários, personagens, chaves, faróis acesos e apagados e barcos. Cada
  uma é editável e pode ser reutilizada como componente.
- **A prancheta "Cena"**, com o começo do jogo ampliado 3 vezes (480×360 vira 1440×1080). Ela
  traz a cor do palco, o cenário e os sprites onde começam, na ordem em que o jogo os desenha, além
  das caixas coloridas e dos textos com o valor inicial. Os sprites de imagem são instâncias das
  pranchetas acima: trocar o aventureiro pela marinheira é trocar a prancheta da instância.

A cena vem do programa estruturado do projeto (`ir`). O JavaScript do jogo nunca é executado nem
lido.

O que fica de fora e é avisado no resumo:
- **Movimento e regras.** Eventos, controles, velocidades e o que muda a cada quadro ficam para
  animar no EdiSVG.
- **Imagens que não são SVG.** Por exemplo, um PNG enviado ao Estúdio não é importado e aparece
  no resumo.

A importação é uma edição só, que Ctrl+Z desfaz inteira, e é tudo ou nada: projetos com mais de
99 imagens vão em partes, e se uma parte falhar as anteriores são desfeitas. Nomes, textos, tamanho
do palco e posições ficam dentro dos limites do editor, para o projeto não ser recusado no meio. Código em `src/renderer/src/szProjectImport.ts`. Testes em
`tests/e2e/szproject-import.test.ts`, que confere a cena por pixels no navegador.

## Guia de estilo e kit Zero Kids (sem anexar a imagem de referência)

O assistente pode seguir um guia de estilo sem que a pessoa anexe a imagem dele a cada conversa.
O primeiro guia é **Zero Kids · Kit de slides**, o kit das aulas em vídeo (o mesmo que as
anotações e os templates do EdiAula seguem): slide 1280 × 720, fundo claro, a apresentadora sempre
à direita (x ≥ 880), Baloo 2 para falar alto e Nunito para explicar, a paleta pelo papel de cada
cor e as caixas de significado (Ação branca, Reação verde com texto amarelo, Pegue! amarela,
Próxima azul-noite), os componentes (cards de objetivo e de passo, opção de quiz, etiquetas,
balões numerados, bloco de código, lista do que aprendemos, card da próxima aula, legenda
numerada), a sequência dos 10 slides e as regras de ouro. Tudo em `src/shared/styleGuide.ts`.

- **No painel Assistente**, **Guia de estilo: Nenhum / Zero Kids · Kit de slides**. Com um guia
  escolhido, o texto dele (`styleGuideText`, até 8000 caracteres) vai no começo de toda mensagem
  da pessoa, antes da conversa recente, que fica com o espaço que sobra do limite de 32000. A
  escolha fica em `localStorage` (`edisvg-style-guide`), como o provedor e o modelo.
- **Nos pipelines**, o pedido do rascunho (`pipelines/prompt.ts`) leva o mesmo guia logo depois
  da primeira linha, antes das instruções da receita, quando a execução não tem um guia de estilo
  em imagem (com um, as cores, as fontes e as regras saem da imagem).
- **Arquivo › Inserir kit Zero Kids** (também na paleta de comandos) põe as peças do guia no
  projeto como um kit de design, pelo mesmo caminho do ZIP (`styleGuideKit` →
  `planDesignKit` → `applyDesignKit`): a folha de paleta com as 15 cores nomeadas, as caixas de
  significado e a seta causa → efeito, os cards, as etiquetas (pílula, "Pause o vídeo", tempo,
  balão numerado, destaque amarelo) e os três fundos (claro, capa, pause e pense), como pranchetas
  "Kit · caixas · Ação", "Kit · cards · Card de objetivo" etc. As fontes Baloo 2 e Nunito dos
  textos são incorporadas como num kit importado, as cores entram na paleta da prancheta aberta e
  tudo é um passo de desfazer. Peças que já estão no projeto (pelo nome) não entram de novo. Os
  pipelines passam a oferecer essas pranchetas ao assistente como componentes, com a instrução de
  preferi-las a desenhar outras.

## Importar um kit de design (`.zip`)

Um kit de design é um ZIP com as peças da arte das aulas: balões, etiquetas, botões, ícones e uma
folha de paleta em SVG, e personagens, ilustrações e logo em PNG, em pastas. Use **Arquivo →
Importar kit de design (.zip)…**, o botão **↥ Importar kit de design** na barra lateral ou a
paleta de comandos.

O que é criado:
- **Uma prancheta por SVG e por PNG**, com o nome "Kit · pasta · arquivo" (por exemplo,
  "Kit · baloes · balao-dica-amarelo"). Cada uma pode entrar numa cena como componente.
  - O SVG é importado como em **Importar SVG**.
  - O PNG vira um recurso de imagem e uma prancheta do tamanho dele, mostrando a imagem inteira.
    Um PNG fora do perfil é convertido para sRGB de 8 bits, como na aba Recursos. O resumo avisa.
- **A paleta.** A folha de paleta é um SVG do kit chamado `paleta…`, `palette…`, `cores…` ou
  `colors…`. Nela, cada cor escrita como texto (`#1b5cf3`) leva o nome do texto anterior. Sem
  folha, entram as 12 cores mais usadas nas peças. As cores vão para a paleta de cada prancheta
  do kit e da prancheta aberta (até 64).
- **As fontes.** Cada texto dos SVGs usa a primeira família do seu `font-family` que o EdiSVG tem
  (as do EdiAula, as mesmas dos pipelines), no peso mais perto. Essas fontes entram no projeto com
  o aviso da SIL Open Font License 1.1. Uma família que o EdiSVG não tem fica com a fonte do
  sistema, e o resumo diz qual é.

Um projeto guarda até 100 pranchetas. Antes de importar, o diálogo mostra as pastas do kit, com
quantas pranchetas cada uma vira e quantas ainda cabem no projeto:
- Abre com as pastas que cabem marcadas, deixando de fora primeiro as maiores. Num kit com 47
  ícones, os ícones ficam desmarcados.
- O botão de importar só libera quando a escolha cabe. O resto pode ir para outro projeto.

Ficam de fora, e aparecem no resumo:
- outros arquivos (texto, fontes, PDF);
- um SVG acima de 1,5 MB ou um PNG acima de 4 MB;
- um SVG que a importação recusa, com o motivo.

O kit pode ter até 600 arquivos e 200 MB. O ZIP é lido no processo principal
(`src/main/designKit.ts`, com `readZipEntry` de `@informach/edi-desktop/zip-read`), sem gravar
nada no disco.

A importação é uma edição só, que Ctrl+Z desfaz inteira, e a prancheta aberta continua aberta.

Nos pipelines, o rascunho pelo assistente recebe as pranchetas "Kit · …" do projeto e as cores do
kit, com a instrução de preferir essas peças a desenhar outras. Para trocar o texto de uma peça, o
assistente muda o texto na instância (substituições), sem editar a prancheta do kit. Uma prancheta
renomeada sem o "Kit · " deixa de ser oferecida.

Código em `src/renderer/src/designKitImport.ts` (o plano) e `kit-import-panel.tsx` (o diálogo).
Testes:
- unitários do plano e da leitura do ZIP;
- `tests/e2e/design-kit-import.test.ts`: o diálogo, o limite, as fontes, a paleta e o Ctrl+Z no
  editor compilado.

## Recursos em evolução

### Fontes WOFF/coleções e imagens na Lottie — incremento 5.36

A importação de recursos aceita fontes WOFF e uma face de coleções TTC/OTC, convertidas sem perda para uma fonte avulsa (WOFF2 continua recusado). Na Lottie, imagens PNG sem nine-slice e sem malha viram camadas de imagem com o PNG incorporado, posição, escala, rotação e opacidade amostradas. [Contrato e gates 5.36](../../docs/reviews/edisvg-2026-10-17/review-lote-5-fontes-externas-lottie-imagens.md).

### Fórmulas — incremento 5.35

Inputs podem ser calculados por fórmulas, na aba *Fórmulas* de Dados: `clamp($input-pontos * 2, 0, 100)`, `se($input-fim, "Acabou", "Jogando")` ou `sen(tempo * 2)` para movimento procedural. As fórmulas são declarativas e tipadas, com limites de tamanho, e nada é executado como código. O input calculado fica somente leitura. [Contrato e gates 5.35](../../docs/reviews/edisvg-2026-10-17/review-lote-5-formulas.md).

### Semântica dinâmica — incremento 5.34

O nome e a descrição acessíveis de um objeto podem seguir um input: em Dados, crie um binding *Semântico* com um modelo como "Placar: {valor} pontos". No painel de semântica, *Anunciar mudanças* transforma o objeto numa região viva para leitores de tela. [Contrato e gates 5.34](../../docs/reviews/edisvg-2026-10-17/review-lote-5-semantica-dinamica.md).

### Malha raster — incremento 5.33

Imagens PNG agora deformam pelo rig. No painel da imagem, *Malha raster* cria uma grade de triângulos (até 16×16). Depois, em Restrições → Malha vetorial, vincule a imagem aos ossos, e os vértices da grade seguem o esqueleto como os de um caminho. HTML, React, Testar e vídeo mostram a deformação; SVG animado e Lottie recusam a malha deformada. [Contrato e gates 5.33](../../docs/reviews/edisvg-2026-10-17/review-lote-5-malha-raster.md).

### Texto em caminho — incremento 5.32

Um texto pode seguir uma curva: em *Texto em caminho*, no painel de texto, escolha uma forma do mesmo grupo e o início em porcentagem. O texto guarda uma cópia do contorno no próprio espaço, então mover o texto leva a curva junto, e editar a forma depois não muda o texto. SVGs importados com `<textPath>` local viram texto em caminho editável, com o mesmo desenho do navegador. Tem uma linha por texto; Lottie continua recusando texto. [Contrato e gates 5.32](../../docs/reviews/edisvg-2026-10-17/review-lote-5-texto-em-caminho.md).

### Shaping complexo e direção automática — incremento 5.31

Textos em árabe, nos scripts índicos e em outros sistemas de escrita com formas contextuais passam a exigir uma fonte que aplique as substituições OpenType desse script (por exemplo `init`/`medi`/`fina` no árabe). Sem elas, as letras sairiam isoladas ou fora de ordem, e Testar/exportar recusa com a explicação. O painel de texto ganha a direção **Automática (primeiro caractere forte)**, que também acompanha texto trocado por dados. [Contrato e gates 5.31](../../docs/reviews/edisvg-2026-10-17/review-lote-5-shaping-bidi.md).

### Ordem de desenho animável — incremento 5.30

Uma animação agora pode trocar a ordem de empilhamento dos filhos de um grupo, ou da raiz da prancheta, em degraus por quadro. No modo Animar, selecione um objeto e use **Subir/Descer neste quadro** em *Ordem de desenho*: cada clique grava uma chave no quadro atual. Estados, blends, camadas e relógios de componente usam a mesma ordem. HTML, React e vídeo preservam o empilhamento; SVG animado e Lottie recusam, sem descartá-lo. Mudar de grupo um objeto citado exige remover as chaves antes. [Contrato e gates 5.30](../../docs/reviews/edisvg-2026-10-17/review-lote-5-ordem-de-desenho.md).

### Trim no SVG animado e na Lottie — incremento 5.29

O recorte animável (5.16) agora chega também ao **SVG animado**, com o caminho trocado exatamente a cada quadro, e à **Lottie**, com formas de retenção por quadro para caminhos abertos. Os dois são amostrados: exatos nos quadros, sem interpolar entre eles. Contornos fechados com trim continuam exigindo HTML/React/SVG na Lottie. [Perfil e gates 5.29](../../docs/reviews/edisvg-2026-10-17/review-lote-5-trim-consumidores.md).

### Máscaras de luminância e pintadas — incremento 5.28

Em **Recortes e máscaras**, escolha o **Modo da máscara**: silhueta da forma (como antes), alpha da pintura ou luminância da pintura. Nos modos pintados a fonte entra com sua cor, gradiente ou padrão e contorno, herdados dos grupos. A importação SVG passa a aceitar máscaras de luminância (o padrão do SVG), gradientes, padrões e contornos na fonte. [Perfil e gates 5.28](../../docs/reviews/edisvg-2026-10-17/review-lote-5-mascaras-pintadas.md).

### Filtros — incremento 5.27

Na seção **Filtros** do painel de efeitos, aplique sombra projetada, desfoque, brilho externo, saturação, escala de cinza ou rotação de matiz; o resumo mostra o filtro atual e **Remover filtro** o retira, sempre com desfazer. O filtro trabalha dentro da transformação do objeto e antes do recorte/máscara, como no SVG. A importação aceita `<filter>` locais com desfoque, deslocamento, sombra, matriz de cor, cor sólida, mistura, composição e junção; funções CSS e entradas de fundo são recusadas. Lottie recusa filtros. [Perfil e gates 5.27](../../docs/reviews/edisvg-2026-10-17/review-lote-5-filtros.md).

### Padrões (tiles) — incremento 5.26

Em **Gradientes e padrões**, escolha **Padrão (tile)** no preenchimento ou no contorno: aplique um modelo (listras, pontos, xadrez, grade) com cores, tamanho, espessura e ângulo, ou ajuste o retângulo e a matriz de um padrão importado. O tile repete formas vetoriais de cor sólida e aparece igual no canvas, Testar, HTML, React, SVG e imagens; Lottie recusa padrões. A importação SVG aceita `<pattern>` locais, inclusive templates `href` e grupos transformados. Projeto v23/blueprint v12; arquivos anteriores migram com backup. [Perfil, achados e gates 5.26](../../docs/reviews/edisvg-2026-10-17/review-lote-5-padroes.md).

### `use` e `symbol` na importação — incremento 5.25

SVGs com sprites e ícones reutilizados agora importam: cada `use` local vira um grupo com uma cópia editável e independente do alvo; `symbol` ganha o ajuste de viewBox (`meet`, `slice`, `none`) e, quando o overflow é oculto, um recorte retangular editável. A revisão da importação informa quantas cópias e recortes foram criados. Referências externas, ciclos, porcentagens e mais de 8 níveis são recusados sem importar nada. Para reutilização viva, use componentes. [Perfil e gates 5.25](../../docs/reviews/edisvg-2026-10-17/review-lote-5-svg-use-symbol.md).

### Imagens e vídeo — incremento 5.24

Em **Exportar**, com uma animação por objeto selecionada, escolha **Sequência PNG · ZIP**, **GIF animado**, **Vídeo MP4 · H.264** ou **Vídeo WebM · VP9**. Cada quadro é desenhado pelo mesmo player do Testar/HTML/React e rasterizado no tamanho e FPS escolhidos (16–3840 px, até 60 FPS). PNG e GIF vão até 3600 quadros e 256 MB; MP4 e WebM vão até 10 minutos a 60 FPS em 1080p (36001 quadros) e 2 GB, e o arquivo chega ao processo principal em partes de 64 MB. PNG preserva alpha; GIF usa até 256 cores por quadro, transparência total ou nenhuma e até 50 FPS; vídeo é opaco, com cor de fundo e dimensões pares. É preciso confirmar a conversão em imagens e, em composições interativas, a exportação somente da timeline. Sem áudio, sem vídeo transparente e sem repetição embutida no vídeo. Projeto continua v22. [Perfil, achados e gates 5.24](../../docs/reviews/edisvg-2026-10-17/review-lote-5-exportacao-raster.md).

### Joysticks 2D — incremento 5.23

Rig v4/projeto v22/blueprint v11 vinculam um pad 2D a um alvo raiz. Eixos X/Y solicitados, envelope local quadrado/circular, canais e bindings compartilham o avaliador de IK/skin. O painel React permite arraste com prévia sem histórico, campos e teclado; cancelar restaura a cena, soltar confirma uma transação. Arquivos anteriores mantêm migração/backup e versões antigas recusam a capability nova. App/núcleo, 82 E2E, Next de produção, comparação independente Lottie e jornada Electron/ASAR passaram; veja o [review 5.23](../../docs/reviews/edisvg-2026-10-17/review-lote-5-joysticks.md) para os limites exatos. O [review integral](../../docs/reviews/edisvg-2026-10-17/full-review-2026-10-18.md) separa o entregue das pendências de lotes 5–6. Não é paridade Rive nem compatibilidade `.riv`.

### Gradientes relativos — incremento 5.22 revisado no perfil publicado

Preenchimentos lineares objectBoundingBox usam limites reais da geometria por quadro após morph/skin, com o mesmo avaliador e registrador amostrado. Bounds degenerados desativam apenas o fill; stroke sólido permanece. Perfil requer fonte path cúbica explícita; linhas/primitivas precisam de conversão autorável com prévia/consentimento. Move-only composto, radial relativo e demais perfis sem prova continuam recusados. Unidades/tipos/build, regressão completa, Next e Electron passaram no perfil documentado. [Contrato e evidências 5.22](../../docs/reviews/edisvg-2026-10-17/review-lote-5-lottie-bounding-box.md). O perfil seguinte é o 5.23 acima.

### Gradientes Lottie — incremento 5.21 revisado no perfil publicado

Perfil inicial 5.21 revisado para preenchimentos userSpaceOnUse/pad, RGB/alpha, transformações próprias e hierarquia local. ObjectBoundingBox, repeat/reflect, paradas mais precisas que porcentagens inteiras e stroke em gradiente são recusados. Composição viewBox/alpha e limites estruturais corrigidos; corpus independente, UI/consentimento/download, regressão completa, Next e Electron passaram no perfil documentado. [Contrato e evidências 5.21](../../docs/reviews/edisvg-2026-10-17/review-lote-5-lottie-gradientes.md). Extensão relativa revisada no 5.22 acima.

### Timeline unificada — incremento 5.20 revisado no perfil publicado

Projeção tipada, timeline virtual e comandos mistos distinguem motion/rig e pranchetas sem proibir IDs históricos válidos. Operador de tempo compartilhado mantém limites/colisões/IDs/hold; locks e falha parcial não publicam alterações. Editor React de curvas preserva draft/teclado/cancelamento e unidades reais. Scroll/foco e agrupamento de chaves densas foram corrigidos; app/núcleo, regressão completa, Next e Electron passaram no perfil documentado. [Contrato, evidências e limites 5.20](../../docs/reviews/edisvg-2026-10-17/review-lote-5-timeline-rig.md).

### Ciclo de animações e rig — incremento 5.19 revisado no perfil publicado

Duplicar um clip conserva seus canais de rig, eventos e vínculos de áudio com IDs novos, sem reconfigurar máquinas/componentes que usam a origem. Excluir remove apenas as dependências pertencentes ao clip, preserva assets/controladores e recusa referências externas/locks. A confirmação permite cancelar. Gates do app/núcleo, 73 E2E, Next produção e Electron completo passaram no perfil publicado, incluindo Cancel/Confirm e histórico exato. Tipos do tooling têm bloqueio concorrente registrado no review. [Contrato e progresso 5.19](../../docs/reviews/edisvg-2026-10-17/review-lote-5-ciclo-animacoes-rig.md).

### Proteção da entrada SVG — incremento 5.18 revisado no perfil publicado

Soltar arquivos sobre campos ou diálogos cancela a ação padrão sem importar; seletores de arquivo habilitados preservam sua seleção nativa. Editabilidade herdada/plaintext-only e fieldsets desabilitados são tratados. Abrir a revisão não aplica o SVG: cancelar preserva o projeto e confirmar cria uma edição reversível. Gates do app/núcleo, tipos/build, 71 E2E, Next produção e Electron passaram no perfil publicado; cursor físico do Explorer não homologado. [Contrato, evidências e limites 5.18](../../docs/reviews/edisvg-2026-10-17/review-lote-5-entrada-svg.md).

### Duplicação de rig — incremento 5.17 revisado no perfil publicado

Duplicar objeto/grupo agora copia trim/morph/solo e seus canais, bindings/listeners e máscaras de camadas. Ossos/skin/restrições exigem um subtree fechado contendo as referências: matrizes de bind são conservadas, não recapturadas automaticamente. Solo exige copiar o grupo inteiro, sem deslocar índices dos canais antigos. Inputs e dados da mesma prancheta continuam compartilhados; use componentes para estado independente. Tipos do app/núcleo, testes unitários, regressão completa de navegador, UI/histórico/reabertura, teclado, ZIP React, Next produção e Electron passaram no perfil documentado. Writers de recursos antigos preservam Rig v3; bloqueios transversais concorrentes estão no review. [Contrato e progresso 5.17](../../docs/reviews/edisvg-2026-10-17/review-lote-5-duplicacao-rig.md).

### Recorte animável — incremento 5.16 revisado no perfil publicado

Selecione um path e abra Restrições para configurar início/fim (%), offset (graus), tolerância de comprimento local e modos por contorno/caminho inteiro. O avaliador aplica o recorte após morph/skin, sem modificar a fonte salva; parâmetros usam os relógios/blends/bindings existentes. O código emite projeto v21/Rig v3/blueprint v10 e preserva a leitura/migração/backup dos formatos anteriores. Arcos nativos exigem conversão explícita com confirmação de aparência. HTML/React usam o runtime real; desde o 5.29 SVG/SMIL animado e Lottie (caminhos abertos) amostram o trim por quadro. No marco 5.16, a duplicação parcial era recusada; o 5.17 acima permite deformadores locais/subrigs fechados, mantendo recusa de referências incompletas. Núcleo, transações, UI, players, regressão completa de navegador/Next e Electron passaram; o review do perfil foi fechado. Demais recursos dos lotes 5/6 e full review continuam pendentes. [Contrato e progresso 5.16](../../docs/reviews/edisvg-2026-10-17/review-lote-5-trim-paths.md).

### Tracejados Lottie e composição — incremento 5.15 revisado

O emissor aceita listas numéricas locais limitadas, repetição de listas ímpares e padrão zero contínuo, com recusa por densidade inicial ou introduzida por deformação. Composições com contorno agora preservam espaços locais de pintura/grupos/transformação global, corrigindo bordas sob transparência; composições somente de preenchimento mantêm seu perfil afim-baked. O antigo caso de curva fechada 5.14 passou após essa correção estrutural. Uma combinação de compensação anisotrópica ainda tem diferença de precisão do consumidor explicitamente verificada, sem aumentar tolerância dos outros perfis. 192 testes do app/99 núcleo, 61 E2E, Next produção e Electron passaram no perfil documentado. [Contrato, diagnóstico e gates 5.15](../../docs/reviews/edisvg-2026-10-17/review-lote-5-lottie-tracejados.md).

### Conversão cúbica e precisão Lottie — incremento 5.14 revisado

O painel de vértices oferece conversão explícita para Bézier cúbica, com miniaturas de geometria, confirmação e uma edição reversível. Não muda o arquivo até salvar, não converte durante exportação e recusa dependências incompatíveis. Arcos usam a aproximação já declarada do editor. A comparação ampliada identificou uma limitação do consumidor Lottie float32: até curvas C sob matriz conforme podem apresentar diferenças nas bordas em quadros amostrados. O novo contrato exige consentimento independente de precisão, além da amostragem; não promete identidade universal de pixels. Gates integrados e Electron passaram no perfil documentado; os limites permanecem explícitos. [Provas, achados e limites 5.14](../../docs/reviews/edisvg-2026-10-17/review-lote-5-conversao-vetorial.md).

### Contornos Lottie — incremento 5.13 revisado no perfil inicial

O compilador mantém geometria e transformação juntas para contornos de paths Bézier cúbicos explícitos, preservando largura local, cap/join, alpha e composição. Inspeção verifica todas as amostras, inclusive anisotropia tardia, com orçamento/cancelamento compartilhados. Renderer independente, UI/download, regressão completa, Next e Electron Save/Cancel passaram. Linhas/primitivas com contorno, tracejados e matrizes não conformes permanecem recusados; não são convertidos silenciosamente. Cores RGB legadas normalizam alpha no parser comum, conforme o navegador de referência. Não representa suporte integral a contornos/Rive/RN. [Achados, limites, gates e pendências 5.13](../../docs/reviews/edisvg-2026-10-17/review-lote-5-lottie-contornos.md).

### Importação clip/mask — incremento 5.12 revisado no perfil inicial

O marco 5.12 introduziu projeto v20/blueprint v9 para permitir primitivas nativas como fontes de recorte/máscara, sem convertê-las silenciosamente em path com rasterização diferente. Pixels estáticos/animados, adversariais, UI/arrastes/duplicação/recuperação, HTML offline, ZIP React, regressão completa, Next e Electron passaram. Arquivos v1–v19 mantêm migração/backup; blueprints v1–v8 mantêm seus contratos. O perfil de importação é local, de uma geometria por definição, userSpaceOnUse e máscara alpha explícita com região absoluta inicialmente não restritiva para a silhueta. Depois de importar, a máscara segue as regras de silhueta do editor, não um recorte regional animável do SVG original. Não é cobertura integral de SVG. [Contrato, achados, gates e pendência de auditoria global 5.12](../../docs/reviews/edisvg-2026-10-17/review-lote-5-svg-efeitos.md).

### Exportação Lottie — incremento 5.11 revisado no perfil inicial

O diálogo oferece Lottie JSON real por animação selecionada, com relatório no Worker, consentimentos explícitos, amostragem limitada e cancelamento. Perfil inicial de grupos/formas com preenchimento sólido; contornos, gradientes, texto/imagens, recortes/componentes/layout são recusados, não descartados. O endpoint inclusivo de once requer um quadro de retenção adicional; loop/ping-pong dependem da política de repetição do consumidor. Não é arquivo de projeto, runtime interativo ou `.riv`. Comparação independente no renderer SVG light 5.13.0, download, Save/Cancel nativo e regressão navegador/Next passaram; isso não homologa outros renderizadores Lottie ou React Native. [Contrato, evidências e pendências 5.11](../../docs/reviews/edisvg-2026-10-17/review-lote-5-lottie.md).

### Importação semântica SVG — incremento 5.10 revisado

Nomes e descrições simples (`title`/`desc`, `aria-label`, referências locais `aria-labelledby`/`aria-describedby`) passam ao modelo editável dentro do perfil publicado. Group/img e elementos decorativos são preservados; controles sem ações, idiomas ainda não modelados, markup rico, IDs ambíguos e referências não suportadas são recusados. Descrição sem nome e metadados fora da conversão recebem aviso e ficam na fonte original; títulos convertidos não recriam o tooltip SVG. O texto visível não incorpora title/desc. Semântica isolada pode ser conferida em Testar. [Gates e limites 5.10](../../docs/reviews/edisvg-2026-10-17/review-lote-5-svg-semantica.md).

### Semântica acessível — incremento 5.9 revisado

O inspetor permite marcar elementos como decorativos, grupos, imagens ou botões com nome/descrição próprios. O marco 5.9 introduziu projeto v19/blueprint v8; o código v21/v10 em desenvolvimento preserva essa semântica. Botões precisam de listener de ativação; elementos decorativos/imagens não podem esconder controles descendentes, inclusive em componentes. Configurações incompletas podem ser salvas; Testar/export interativo recusa contradições antes de assumir o SVG. Export estático não anuncia botões inativos. [Perfil e gates 5.9](../../docs/reviews/edisvg-2026-10-17/review-lote-5-semantica.md). Não representa acessibilidade integral ou homologação por leitor de tela/dispositivo.

### Cobertura e fontes alternativas — incremento 5.8 revisado

O painel de texto permite ordenar até sete fontes incorporadas alternativas e mostra diagnóstico de cobertura cmap por grupo de caracteres. Novos testes/exports portáteis exigem cobertura na cadeia; você pode continuar editando e salvando o projeto para corrigir o texto/fontes. No marco 5.8 o formato passou a projeto v18/blueprint v7, com backup de migração e contratos históricos preservados. Cobertura não comprova shaping/ligaturas nem substituição do Rive. [Review e gates do 5.8](../../docs/reviews/edisvg-2026-10-17/review-lote-5-tipografia.md).

### Desenho portátil — incremento 5.7 revisado

Canvas, Testar, HTML interativo e React usam a descrição gráfica compartilhada de `edi-motion`. No marco 5.7, o compilador passou a emitir blueprint v6 com dados visuais tipados e catálogo raiz só dos recursos usados; o projeto permaneceu v17. O HTML constrói o desenho a partir desses dados validados, sem repetir os bytes das fontes/imagens no markup. O novo loader libera seus recursos e restaura o SVG original ao encerrar. Blueprints anteriores v1–v5 permanecem aceitos pelo loader histórico. [Review, verificações e pendências](../../docs/reviews/edisvg-2026-10-17/review-lote-5-visual-portatil.md). Não equivale a homologação de React Native ou conclusão do lote 5.

### Recortes e máscaras alpha — incremento 5.6

O inspetor associa recorte e máscara a outro caminho da mesma prancheta, com regra não zero/par-ímpar e intensidade alpha. A fonte acompanha transformações e geometria deformada, mesmo oculta. Máscara de silhueta usa sua própria opacidade TRS; não representa pintura/luminância nem opacidade dos pais. Canvas, Testar, HTML interativo e React compartilham o cálculo; cada player possui definições mutáveis isoladas. Projeto canônico v17 aceita v1–v16 pelo migrador/backup existente; blueprint v5 mantém v1–v4. O exportador antigo de clips recusa este perfil; importação de defs clip/mask continua pendente. [Perfil e revisão 5.6](../../docs/reviews/edisvg-2026-10-17/review-lote-5-recortes.md).

### Gradientes — incremento 5.5

O inspetor permite gradientes lineares/radiais em preenchimento/contorno de formas, textos e grupos: 2–32 paradas, alpha, coordenadas, spread e matriz local. Estilos, herança, reparenting e overrides preservam o contrato; aplicar cor sólida troca o canal correspondente. SVG/HTML/React usam definições deduplicadas por conteúdo. A importação SVG preserva gradientes/templates locais dentro do perfil publicado e recusa referências externas/defs não suportados. [Perfil, review e evidências](../../docs/reviews/edisvg-2026-10-17/review-lote-5-gradientes.md). Múltiplas pinturas/efeitos adicionais continuam no lote 5; recortes e máscaras alpha seguem o perfil 5.6 acima.

### Nine-slice visual — incremento 5.4

Selecione uma imagem para editar dimensões e ativar **Preservar bordas com nine-slice**. Informe as quatro bordas em pixels da origem; centro/faixas esticam e cantos conservam tamanho quando possível. Layout responsivo usa as mesmas células em Testar/HTML/React. No marco 5.4, o formato passou a v16/blueprint v4; o formato atual v21/v10 em desenvolvimento mantém essa extensão e o backup existente. A imagem permanece deduplicada, e pintura vetorial não é oferecida como edição de raster. Perfil, filtragem e limites no [review 5.4](../../docs/reviews/edisvg-2026-10-17/review-lote-5-imagens-slice.md). Ainda não encerra lotes 5–6/full review.

### Áudio por eventos — incremento 5.3

Na aba Recursos, importe WAV PCM16 e associe a um evento existente da timeline em **Efeitos de áudio por evento** (seção recolhida no fim da aba, que só aparece quando há áudio), com volume e alternativa textual. A prévia Testar e as exportações HTML interativo/React começam sem som, oferecem ativação/volume e mostram alternativas também desativadas. API/ref inclui `enableAudio`, `disableAudio`, `setAudioVolume`, `inspectAudio`, `onAudioCue` e `onAudioStateChange`; a API do player também oferece `destroyAsync`. Há um mixer por cena, 32 vozes e cache por hash. São efeitos pontuais, não trilha sonora contínua. SVG/HTML de timeline exigem confirmação explícita pela perda. Contratos, evidências e limitações no [review 5.3](../../docs/reviews/edisvg-2026-10-17/review-lote-5-audio.md). Restante do lote 5, lote 6 e full review permanecem em execução.

## Executar e distribuir

Requer Node.js 24.15.0, pnpm 9.15.0 e o workspace da raiz. O alvo homologado da suíte é Windows x64.

```sh
pnpm install --frozen-lockfile
pnpm --filter @informach/edisvg dev
```

Execute a instalação na raiz. `dev` abre o Electron; `build` compila main/preload/renderer e `start` abre a compilação. Login e licença vêm do SDK compartilhado; use o [guia de desenvolvimento Edi](../../docs/desenvolvimento-edi.md) para preparar um ambiente local, sem credenciais de produção.

```sh
pnpm --filter @informach/edisvg build
pnpm --filter @informach/edisvg start
```

Distribuição comercial usa o pipeline comum da suíte, NSIS e GitHub Releases público `informach/edi-releases`. Manifestos e inventários têm assinatura Ed25519 própria; isso não é Authenticode. Os scripts legados de pacote portátil não substituem esse pipeline. Builds locais não publicam nem atualizam os clientes. Consulte o [padrão desktop](../../docs/arquitetura-desktop.md).

## Estrutura

- `src/main`: janela Electron, arquivos, clientes de IA e servidor MCP.
- `src/preload`: API restrita entre Electron e interface.
- `src/renderer/src`: editor, exportações e painel do assistente.
- `src/renderer/public`: mascote vetorial original.
- `src/shared`: animação, validação de projetos e ferramentas de IA.
- `scripts`: verificações, pacote e atalho.

## Claude Code e Codex

**Assistente** abre o chat no editor. Escolha o provedor e, opcionalmente, o modelo. Modelo vazio usa o padrão do cliente. Faça login nos clientes oficiais pelo terminal antes de usar o painel (`claude` ou `codex login`). O aplicativo usa esses logins existentes sem armazenar ou copiar credenciais. A conversa fica em memória; **Nova conversa** limpa o histórico; **Parar** encerra a solicitação.

Claude recebe apenas ferramentas MCP do EdiSVG. Codex roda em diretório separado com sandbox `read-only` e sem configuração global. Isso não é isolamento completo de leitura do computador. Ambos recebem instruções para atuar nas ferramentas do editor, sem flags de bypass de permissões.

Use o botão de conexão do assistente para registrar o MCP no cliente escolhido; essa ação explícita configura a autenticação limitada à ferramenta. Não copie tokens para prompts, projetos ou logs. MCP escuta apenas em `127.0.0.1:47322`, exige token e licença, recusa Origin de navegador e valida parâmetros. Estar no mesmo computador não autoriza acesso. A porta é diferente da usada pelo EdiAula.

Ferramentas: `get_overview`, `get_objects`, `get_object`, `get_attribute`, `get_animation`, `get_track`, `edit_document`, `select_clip`, `select_artboard`, `get_component`, `get_component_value`, `set_transform`, `set_animation`, `rename_project`, `seek_frame`, `add_keyframe`, `undo`, `redo`. `edit_document` usa a mesma transação da interface, exigindo projeto, sessão e revisão recém-inspecionados; leituras grandes têm paginação explícita. O histórico é compartilhado entre edições manuais e da IA: desfazer atua na última edição do projeto, independentemente de quem a fez. A integração usa CLIs, não chamadas diretas às APIs pagas. Login, conectividade e limites da conta afetam as respostas.

## Projetos e escopo

Fontes TTF/OTF de face única exigem consentimento explícito de incorporação, fontAssetId tipado, carga efetiva e preservação de avisos nas exportações ([perfil 5.2](../../docs/reviews/edisvg-2026-10-17/review-lote-5-fontes.md)). WOFF2/coleções não são aceitos. O [perfil 5.8](../../docs/reviews/edisvg-2026-10-17/review-lote-5-tipografia.md) acrescentou cobertura por cluster e fallback incorporado verificável; carga da fonte e cobertura são validações diferentes. Shaping avançado, texto em caminho e conversão em contornos ainda não estão homologados. Áudio por eventos consta no perfil 5.3 acima.

A aba Recursos é um painel de assets como o do Rive: grade com miniaturas em seções Imagens / Fontes / Áudio (a fonte aparece como "Aa" nela mesma), o botão **+** importa PNG estático, WAV PCM16 limitado ou TTF/OTF do perfil descrito acima, e arquivos arrastados do Explorer para a aba entram juntos (os que pedem confirmação, como fontes e PNG convertido, abrem o diálogo um por vez). Clique seleciona e mostra nome (editável, também com F2), detalhe, tamanho e uso; clique direito ou ⋯ abre as ações: **Inserir na prancheta** (também duplo clique ou Enter) ou **Aplicar ao texto selecionado**, **Substituir arquivo…** (mesmo tipo; tudo que usava o antigo passa a usar o novo, a imagem mantém centro e largura e ajusta a altura, e o recurso mantém o nome), **Salvar no disco…** (grava o recurso como arquivo próprio, PNG, WAV, TTF ou OTF, com o nome dele, para importar com **+** em outro projeto), Renomear e Excluir. Arrastar uma imagem da grade para a prancheta a insere com o centro no ponto solto. O selo na peça diz em quantos lugares o recurso é usado; recurso sem uso aparece esmaecido, e Excluir fica desabilitado (com o motivo) enquanto estiver em uso. Conteúdo idêntico compartilha identidade e bytes. O catálogo inteiro cabe em 12 MB, 48 milhões de pixels e 256 recursos (cada arquivo continua com até 4 MB e cada imagem com até 16 milhões de pixels; o arquivo do projeto vai até 24 MB): antes de importar, o painel confere e, se não couber, diz quanto o projeto já usa e quanto o arquivo soma, em vez da recusa técnica. Normalização de PNG fora do perfil requer consentimento por perda de metadados/perfil de cor e não altera o original. SVG/HTML/React levam imagens e fontes offline uma vez por conteúdo. WAV PCM16 é reproduzido por eventos no perfil 5.3 descrito acima; formatos adicionais e áudio contínuo não estão certificados.

Estado em 18/10: projeto v22 com `artboards[{id,name,scene}]`, `defaultArtboardId` e catálogo raiz `assets`; blueprint emitido v11/Rig v4 para joystick. Não existe `project.scene` na persistência: `state.scene` é apenas a referência de workspace para a prancheta aberta. Use `artboardScene` na leitura do documento e `bindActiveArtboard`/`replaceActiveScene` no canvas. Arquivos v1–v21 preservam migração/validação e backup exato no primeiro salvamento. Preferências ficam separadas em `edisvg-workspace`, nunca no histórico do conteúdo. O [review 5.23](../../docs/reviews/edisvg-2026-10-17/review-lote-5-joysticks.md) registra os gates do perfil atual; o [review integral](../../docs/reviews/edisvg-2026-10-17/full-review-2026-10-18.md) documenta o que falta nos lotes 5–6. Não confundir o formato vigente com os marcos históricos abaixo.

**Artboards** cria, dimensiona, renomeia, duplica, define a prancheta inicial e exclui com confirmação/Undo. HTML e SVG usam a prancheta aberta; JSON conserva o projeto inteiro. Na hierarquia, Shift/Ctrl/Meta + clique seleciona várias camadas; **Agrupar**, **Desagrupar** e **Grupo pai** usam comandos atômicos, conservando IDs/trilhas e o espaço das transformações. Reorganização que alteraria transparência composta ou atravessaria grupos animados é recusada explicitamente, não aproximada.

**Arquivo** abre/salva projetos `.edisvg` com diálogos nativos. Ctrl+O abre, Ctrl+S salva no arquivo atual (ou pede um destino no primeiro salvamento) e Ctrl+Shift+S abre Salvar como. O título mostra o nome do arquivo e um ponto quando há alterações pendentes. Abrir outro projeto ou fechar a janela oferece Salvar, Descartar e Cancelar. Cancelar o diálogo de salvamento também cancela o fechamento/substituição. Falhas de gravação mantêm o documento pendente; a escrita usa um temporário no mesmo diretório, sincroniza seu conteúdo e só então substitui o destino. As exportações HTML, SVG e JSON continuam usando Salvar como.

O `.pen` é a referência de design e permanece intacto; não é o formato de projeto do aplicativo. Projetos v22 preservam identidade, pranchetas, animações por objeto, recursos e Rig v4, além dos presets legados. Arquivos v1–v21 são migrados em memória; no primeiro salvamento sobre o original, o app cria antes uma cópia byte a byte `.v<versão>.<uuid>.bak` no mesmo diretório. Falha de backup impede a substituição. Para restaurar, copie esse backup para outro nome `.edisvg` e abra-o; não substitua o original sem conferir ambas as versões. Alteração externa bloqueia o salvamento comum e orienta Salvar como. Versões/campos futuros são recusados sem remoção silenciosa. O histórico guarda até 100 edições e 32 MB, contando metadados dos checkpoints e corpos únicos de recursos referenciados (não um teto exato da memória do processo); abrir outro projeto limpa o histórico. Ctrl+Z desfaz, Ctrl+Shift+Z ou Ctrl+Y refaz. Navegação/seleção não é edição; desfazer mantém o contexto da timeline quando possível.

Desenho vetorial, caneta Bézier, edição de vértices e propriedades por objeto funcionam. Em **Nova animação**, defina nome, FPS e duração; selecione um objeto, grave a pose e use Autochave para editar transformações em outros quadros. A timeline apresenta trilhas reais de x/y/rotação/escala/opacidade/pivô/skew. Clique ou arraste na régua de quadros para mover o cursor (a alça verde marca o quadro): durante o arraste só a prévia e o timecode acompanham, e ao soltar o quadro fica, pronto para gravar pose; vale também para a timeline dos presets globais. Shift/Ctrl seleciona várias chaves; **Mover / copiar** aplica deslocamento e escala temporal de uma vez. Zoom temporal virtualiza linhas/glifos; chaves próximas indicam agrupamento e podem ser separadas ampliando o zoom. Onion skin e área de trabalho são contexto de prévia, não alteram o export. Arraste uma chave para reposicioná-la ou use **Editar chave** (também Enter) para quadro, valor e interpolação linear/degrau/Bézier; a prévia gráfica usa o avaliador real, com alças Bézier arrastáveis/teclado e elástico oscilatório. No canvas, alças de escala/rotação, pivô local, espelhamento, alinhamento/distribuição, posição global e grade são operações reais e reversíveis. Escape, cancelamento de ponteiro, perda de foco e descarte da interface cancelam o arraste sem modificar o projeto. Colisões não substituem outras chaves. **Duplicar** conserva conteúdo com IDs novos. Os presets globais continuam separados como legado: seus marcadores não guardam poses. O [motor tipado](../../packages/edi-motion/README.md) é compartilhado pelo editor e pelo HTML offline; SVG é amostrado no FPS do documento (60 Hz para presets), com diagnóstico e limite de recursos. Interação fixa pertence somente à demonstração.

O [review de vetores/importação/workspace](../../docs/reviews/edisvg-2026-10-17/review-lote-2-vetores.md) registra o núcleo de autoria. O [review de layouts/dados/React](../../docs/reviews/edisvg-2026-10-17/review-lote-3-layout-dados.md) registra layout responsivo local, modelos/listas/links, ZIP React e prova Next.js. O catálogo seguro de assets e os perfis vetoriais de rig/morph/solo/skin/joystick já estão integrados nos reviews 4 e 5. Tipografia/SVG avançados, malha raster, scripts, colaboração, formatos adicionais e React Native continuam pendentes no [review integral](../../docs/reviews/edisvg-2026-10-17/full-review-2026-10-18.md).

A recuperação nativa fica em `userData/recovery-v1.json`, fora da instalação, com formato versionado, validação e escrita atômica. Ao iniciar, o app oferece recuperar ou descartar o rascunho antes de substituí-lo. Recuperar cria uma cópia sem associação ao arquivo original. Um marcador de limpeza impede recuperar novamente um autosave antigo após salvar/descartar. Cópia inválida ou erro de leitura bloqueia a edição e preserva os bytes. A cópia anterior do navegador é migrada apenas se ainda não houver registro nativo. No modo navegador, a recuperação usa a cópia local e confirmação explícita.

## Rig e deformação em execução

Perfil vetorial implementado e revisado nos [reviews 4.2](../../docs/reviews/edisvg-2026-10-17/review-lote-4-canais-deformacao.md) e [4 integrado](../../docs/reviews/edisvg-2026-10-17/review-lote-4-integrado.md): Design edita a referência; Animar/Testar usam FK/IK limitado, distância/cópia/caminho, skin de âncoras/alças, morph e solo. Canais/bindings compartilham clocks, blends e interrupções com TRS. Rig v1/v2 permanecem aceitos; v3 acrescenta trim no [perfil 5.16](../../docs/reviews/edisvg-2026-10-17/review-lote-5-trim-paths.md), v4 acrescenta o [joystick 2D limitado 5.23](../../docs/reviews/edisvg-2026-10-17/review-lote-5-joysticks.md), sem rebaixar a versão nas edições. A [duplicação 5.17](../../docs/reviews/edisvg-2026-10-17/review-lote-5-duplicacao-rig.md) conserva subrigs fechados e matrizes de bind. O projeto atual é v22; malha raster/triangulação permanece pendente. A timeline mista 5.20 foi revisada no perfil publicado, sem concluir o lote 5.

## Verificação

Para reutilizar uma prancheta, abra **Artboards → Reutilizar outra prancheta como componente** na prancheta de destino. O inspector configura tamanho/encaixe/clip e overrides; **Adicionar ao rascunho** não grava o documento, **Aplicar instância** grava tudo como uma edição. Instâncias sem lógica/layout próprio mantêm o perfil de pose-base ou animação sincronizada à fase externa. Componentes com lógica/layout têm sessões independentes por instância, uma única coordenação temporal da cena, inputs iniciais locais e máquina inicial configurável. Offset não se aplica a esse perfil; referências incompatíveis são recusadas. O painel Testar expõe componentes, modelos e listas sem modificar o projeto. HTML/SVG animados com componentes exigem uma animação por objeto selecionada. Referências cíclicas, exclusão de origens em uso e excesso de custo expandido são recusados atomicamente.

```sh
pnpm --filter @informach/edisvg check
pnpm --filter @informach/edisvg typecheck
pnpm --filter @informach/edisvg test
pnpm --filter @informach/edisvg build
pnpm --filter @informach/edisvg test:e2e
pnpm edi:test:native edisvg
```

Os testes cobrem geometria, animação predefinida, exportações, arquivos reais, recuperação, validação e MCP HTTP. `check` verifica sintaxe, não tipos. `typecheck` verifica TypeScript novo e dependências; JavaScript legado ainda não possui `checkJs` integral. E2E exige Chromium do Playwright (`pnpm --filter @informach/edisvg exec playwright install chromium`) ou o canal instalado `EDISVG_TEST_BROWSER_CHANNEL=msedge`/`chrome`; usa perfis descartáveis, renderer compilado, download real e execução do HTML produzido. Não usa arquivos pessoais, conta real ou IA paga. O harness nativo cobre licença/expiração/IPC e preservação; não deve ser confundido com homologação completa de autoria ou de todos os diálogos.

Não copie `node_modules` entre apps; dependências e lockfile são geridos pelo workspace pnpm.

## Plano de construção

O estado atual dos lotes aprovados em 17/10 está no [plano de implementação](PLANO-DE-IMPLEMENTACAO.md#execução-autorizada-em-17102026). A análise e os 90 requisitos anteriores continuam preservados. As seções abaixo são histórico de incrementos anteriores à evolução atual; números de testes, versões, pendências e instruções históricas não substituem o estado acima nem os gates do plano.

As entregas seguem dependências técnicas. Cada incremento deve ter testes relevantes, build e pacote atualizados. Não marcar uma etapa como concluída apenas porque a tela existe. IA deve chamar as mesmas operações usadas pela interface e respeitar o histórico do projeto.

| Etapa | Entrega | Critério de conclusão | Situação |
| --- | --- | --- | --- |
| 1. Base confiável | Histórico compartilhado, documento versionado, salvar/abrir, recuperação e indicação de alterações | Reabrir sem perda de dados; desfazer/refazer edições manuais e da IA; cancelar operações sem modificar arquivo | Em andamento |
| 2. SVG e camadas | Importação segura de SVG, objetos com IDs, grupos, seleção, visibilidade, bloqueio e transformações por objeto | Importar um SVG real, editar um elemento, salvar/reabrir e exportar preservando os demais | Implementa??o b?sica; valida??o nativa pendente |
| 3. Animação real | Trilhas por propriedade, keyframes com valores, interpolação, duração e múltiplas animações | A timeline calcula a mesma pose no editor e na exportação; cada animação mantém suas próprias chaves | Planejada |
| 4. Estados e interação | Criação de estados/transições, condições, inputs, eventos e prévia | Montar uma interação nova sem alterar código e reproduzi-la no player | Planejada |
| 5. Rig e deformação | Hierarquia de ossos, pivôs, IK e, depois, malha/morph | Manipular um membro sem mover o personagem inteiro e salvar o rig | Planejada |
| 6. IA ampliada | Ferramentas de objetos, trilhas e estados; progresso, cancelamento e edições agrupadas | Claude e Codex completam uma tarefa real por ferramentas, com desfazer e mensagens de erro verificadas | Planejada; integração básica já existe |
| 7. Exportação e distribuição | Player web fiel ao editor, pacote interativo, instalador e revisão de desempenho/acessibilidade | Projeto exportado funciona offline e instalação Windows passa pelos fluxos essenciais | Exportação declarativa e player web implementados; homologação Windows e distribuição pendentes |

### Incremento 1.1 — implementado

- Desfazer/refazer compartilhado entre interface e IA, com botões, atalhos e menu desktop.
- Limite de 100 edições, isolamento das cópias e descarte de redo ao criar uma nova edição.
- Abertura de projeto limpa o histórico; abertura durante uma resposta da IA é impedida.
- Cópia local e arquivo preservam os campos atuais do documento, incluindo modos e inputs.
- Validação de propriedades antes da edição; falha de armazenamento local é informada.
- Testes de histórico, persistência e compatibilidade, além da suíte existente.

### Incremento 1.2 — implementado; validação nativa pendente

1. Marcadores por animação, preservados na alternância, no histórico e nos arquivos. Projetos anteriores migram ao abrir, sem perder as chaves que já guardavam.
2. A máquina de estados usa sua animação de prévia sem trocar a animação selecionada no documento.
3. Ctrl+S, Salvar como, nome/caminho e indicador de alterações pendentes.
4. Escrita atômica e proteção ao fechar/abrir, incluindo cancelamento e erro de gravação. Operações de arquivo são serializadas; ferramentas MCP são recusadas temporariamente enquanto há diálogo de arquivo. Descartar remove a cópia local pendente para não recuperá-la na próxima abertura.
5. A recuperação local restaura os dados atuais do documento como projeto sem arquivo associado, evitando sobrescrever automaticamente um arquivo de uma sessão anterior. Não é recuperação garantida contra falha do disco nem substitui o salvamento em arquivo.

### Incremento 2.1 — implementado; validação nativa pendente

**Novo projeto (Ctrl+N)** cria um documento vazio de 1080 × 1080, sem vínculo com o arquivo anterior. Alterações pendentes passam pelo diálogo Salvar/Descartar/Cancelar. O painel permite adicionar um retângulo ou usar **Importar SVG (Ctrl+I)**.

**Fechar projeto (Ctrl+W)**, no menu Arquivo e na janela Arquivo, fecha o projeto sem fechar o app. Alterações pendentes passam pelo mesmo diálogo, e um projeto em branco nunca editado fecha sem pergunta. Fica a tela "Nenhum projeto aberto" (`closedScreen.js`), com Novo, Abrir e Importar SVG. Ela não é um diálogo, então um pedido do EdiAula ou um `.edisvg` aberto por outro programa abre no lugar dela sem perguntar nada. Por baixo há um projeto em branco, sem arquivo e marcado como salvo (`projectFiles.close()`): nada a recuperar nem a salvar ao sair. A primeira edição dele (importação, pipeline) tira a tela. Enquanto ela está aberta, os atalhos do editor esperam, e Salvar, Desfazer, Refazer, Fontes e Assistente avisam que não há projeto aberto.

A importação substitui a arte atual e pode ser desfeita. Aceita grupos, paths, retângulos, círculos, elipses, linhas, polígonos e texto simples. Camadas importadas possuem seleção, nome, visibilidade, bloqueio e transformações individuais. Grupos bloqueados impedem editar as transformações dos descendentes. O SVG original é preservado como dado no projeto; somente o modelo validado é renderizado.

Scripts, eventos e referências externas são recusados. Gradientes, máscaras, imagens, símbolos/use, estilos complexos e outros recursos ainda não são suportados; nesses casos a importação informa o erro e mantém a arte anterior. A validação automatizada cobre o modelo, persistência, histórico, exportação e rejeições antes do parser; o ciclo completo com o parser XML e os diálogos ainda precisa ser validado na janela Electron.

O formato de projeto agora é versão 2: esta versão abre arquivos da versão 1, mas aplicativos anteriores não abrem o novo formato. As exportações HTML e SVG usam os objetos do documento atual. As animações continuam globais e predefinidas; estados interativos do mascote não são aplicados aos SVGs importados.

### Próximo incremento — 2.2

Ampliar a compatibilidade de importação e implementar manipulação direta no canvas, duplicação e agrupamento. Depois, avançar para trilhas e keyframes por objeto.

### Publicação na web

Hoje é possível exportar HTML independente, SVG animado e Animação para web. O arquivo `.edisvg` continua sendo o projeto editável. A exportação `.edi-animation.json` é declarativa e usa o player web compartilhado de edi-motion, com os mesmos estados, recursos e controles públicos. O ZIP do player inclui tipos, exemplos e licenças para qualquer aplicação web. A homologação do diálogo nativo do Windows e a publicação do instalador continuam separadas da implementação. Não há importação/exportação de `.riv` nem compatibilidade com o runtime do Rive.

Antes de considerar a etapa 1 concluída, ainda é necessário testar os diálogos e fechamento na janela Windows e uma solicitação real de cada provedor. Os testes automatizados exercitam o controlador de arquivos com diálogos simulados; a execução Electron e os modelos não foram validados neste ambiente restrito.

A validação visual/nativa continua pendente. A curva de interpolação e os ossos ainda representam o protótipo. O mascote de demonstração mantém sua lista de camadas ilustrativa; projetos novos e SVGs importados usam a hierarquia real descrita acima.

## Pintura no inspetor (27/10/2026)

No modo Design, selecione uma forma e clique na amostra de **Preenchimento** ou **Contorno** no painel direito. O seletor flutuante permite escolher a cor pela área de saturação/luminosidade, ajustar matiz e opacidade, amostrar a tela ou usar uma cor da paleta da prancheta. O hexadecimal continua disponível como entrada opcional. **Aplicar cor** cria uma única edição desfeita pelo histórico; os rascunhos no seletor não alteram a arte. Os botões `+` e `−` ativam ou removem cada pintura, e a espessura do contorno fica logo abaixo. Gradientes e padrões, estilos e paleta ficam em seções expansíveis. Organização, efeitos, acessibilidade e layout também começam recolhidos; pintura e transformação permanecem à vista. Foram removidos textos explicativos do inspetor, sem retirar os controles dessas seções. O formato do projeto e os contratos de pintura permanecem os mesmos: uma pintura por canal, sem camadas múltiplas de fills/strokes como no Rive.

O ajuste foi integrado à `main` local, sem push. Build, typecheck, teste de conversão de cor, 290 testes do app e 119 E2E passaram. A inspeção visual foi feita por captura do renderer compilado. Ainda falta validação manual na janela Electron com mouse e teclado.

## Inspetor da prancheta (27/10/2026)

Sem objeto selecionado, o painel direito configura a prancheta ativa. Nome, largura e altura são editados diretamente; o vínculo de proporção ajusta a outra dimensão na mesma edição. O painel apresenta layout dos filhos com fluxo horizontal, vertical ou grade, alinhamento, distribuição, espaços, direção, quebra de linha, padding por lado e recorte. Essas alterações usam os comandos de prancheta e layout existentes, entram no histórico e são preservadas no projeto e nos consumidores compatíveis.

Posição, origem, escala, rotação e opacidade nesse painel afetam somente a disposição da prancheta no editor, conforme decisão do titular. Elas são preferências locais por prancheta, recuperadas no workspace, sem mudar o SVG ou o arquivo `.edisvg` exportado. O modo Design mantém a timeline compacta para dar espaço ao canvas e ao inspetor; Animar preserva a timeline completa. A lista de pranchetas à esquerda mantém criação, seleção, duplicação, definição inicial e exclusão, sem repetir os campos de nome e tamanho.

Modelo, instância e margem do artboard mostrados na referência do Rive não têm uma propriedade equivalente na raiz do documento atual; não foram apresentados como controles sem efeito. Os modelos e instâncias de dados existentes continuam no modo Estados, e margens dos itens continuam no editor de layout avançado. A captura do renderer e o E2E do inspetor cobrem aparência, persistência local, edição do documento e Desfazer; a suíte E2E completa passou com 119 testes. Ainda falta avaliação manual na janela Electron.

Na segunda passagem, os campos ficaram no padrão do Rive: valor junto do eixo, unidade colada ao número (`%`, `°`, `px`) e contorno só ao passar o mouse ou editar. Arrastar o rótulo curto (X, Y, W, H, ângulo, opacidade, espaços e padding) altera o valor 1 por pixel, com Shift ×10 e Alt ×0,1. Nos campos de disposição a prancheta acompanha o arraste; nos campos do documento o valor é aplicado uma vez ao soltar, numa única entrada de histórico. Origem e escala ganharam vínculo de eixos, que preserva a proporção do momento da edição. O recorte subiu para o bloco da prancheta, desabilitado enquanto o layout dos filhos estiver desligado, porque o recorte pertence ao contêiner de layout. A linha do Rig segue o mesmo estilo das seções recolhíveis, com a contagem à direita. Typecheck, os 290 testes do app e os 120 E2E passaram; a avaliação manual na janela Electron continua pendente.

O tamanho da prancheta ganhou modo por eixo (projeto v24, blueprint v13), abaixo de W/H: **Fixo** usa o tamanho de design, **Conteúdo** ajusta a prancheta aos filhos e **Preencher** ocupa o contêiner do player. Os modos exigem o layout dos filhos; sem layout, a prancheta é sempre fixa e o seletor fica desabilitado. Ao ligar o layout, os dois eixos começam em Preencher, que é o comportamento dos layouts anteriores ao campo. Em Conteúdo, W/H aparecem atenuados porque passam a valer só como tamanho de design, e a moldura do editor acompanha a proporção calculada. Conteúdo recusa filho direto em fluxo que preencha ou use porcentagem no mesmo eixo; filhos absolutos não entram na medida e são aceitos. SVG animado e Lottie continuam sem layout responsivo: recusam ou pedem confirmação da conversão, como antes. Arquivos com o campo exigem esta versão; arquivos v23 abrem e migram sem mudança. Passaram typecheck, 291 testes do app, 179 do `edi-motion` e os 121 E2E; falta a avaliação manual na janela Electron.

Modelo e instância da prancheta (projeto v24, blueprint v13) ficam no topo do inspetor, como no Rive. **Modelo** liga um dos modelos de dados da prancheta (ou Nenhum) e **Instância** escolhe qual instância desse modelo a prancheta usa ao iniciar; ambos entram no histórico. Modelos e instâncias continuam sendo criados no modo Estados. Lá, ao criar um link para um campo do modelo da prancheta, o alvo padrão passa a ser **Instância da prancheta**: o link segue a instância ligada em vez de uma instância fixa. Links existentes continuam fixos. Links da prancheta não atravessam listas, porque os itens de lista são próprios de cada instância. Um link de duas vias da prancheta recusa outro link de duas vias fixo no mesmo campo do modelo. Trocar de modelo com links da prancheta é recusado até refazê-los. No diálogo Testar, **Instância ligada à prancheta** simula a troca em execução; HTML e React expõem `bindDataInstance(id)`, `getDataInstance()` e `getData()` sem id para a instância ligada. Escolher a instância de dados de um componente e ligar componentes a dados da prancheta pai ficam para etapas seguintes.

Os campos do inspetor (prancheta e transformação do objeto) mostram e gravam no máximo duas casas decimais. Um valor diferente de zero que viraria 0 é recusado com aviso; valores antigos menores que 0,01 aparecem com dois algarismos significativos. Sair de um campo sem alterá-lo não grava nada. Os demais formulários, como gradientes, curvas, rig e inputs do Testar, mantêm a precisão completa. O [full review de 27/10](../../docs/reviews/edisvg-2026-10-17/full-review-2026-10-27-inspetor.md) registra os 13 achados desta frente e as correções.

## Pintura e efeitos de caminho no padrão do Rive (29/10/2026)

As linhas de **Preenchimentos e contornos** seguem o Rive: amostra (abre o seletor de cor), hexadecimal editável, opacidade em % com arraste no rótulo, olho para ocultar e − para remover. Pinturas ausentes não ocupam linha; o **+** do cabeçalho adiciona a que falta, ou oferece as duas. A espessura do contorno fica abaixo das linhas, em px. Ocultar grava opacidade 0: a cor e o gradiente continuam no projeto e mostrar de novo devolve a opacidade anterior na mesma sessão (depois disso, 100%). O formato do projeto não mudou nesse primeiro passo.

Formas e caminhos aceitam **camadas extras** de preenchimento e contorno (projeto v25, blueprint v14). Com a pintura base já presente, o **+** acrescenta uma camada daquele tipo; sem ela, cria primeiro a base. As linhas aparecem na ordem do desenho: as camadas extras por cima (a última adicionada no topo), depois o contorno e o preenchimento do próprio objeto. Cada camada extra tem cor sólida, opacidade, olho (visibilidade própria, sem mexer na opacidade) e −; as de contorno têm espessura. São até 16 por objeto. No documento, a camada é `paintLayers` no objeto e aceita também gradiente ou padrão tipado (pelo assistente; o painel edita cor sólida, e escolher uma cor troca o gradiente da camada por ela).

Cada camada visível é desenhada como uma cópia da geometria logo depois da forma, no mesmo grupo do objeto. Assim ela acompanha transformações, deformações do rig, layout, recortes e máscaras, e todos os pontos que reescrevem o caminho (player, runtime de clips, layout, prévias do editor, edição de vértices, papel vegetal, SVG animado) atualizam as cópias junto. Canvas, Testar, HTML interativo, React, imagens/vídeo e SVG (estático e animado) desenham as camadas. Limites: as camadas não são animáveis nem ligáveis a dados (cores animadas ou ligadas continuam no preenchimento/contorno base); não se reordenam no painel; não combinam com filtro nem com fonte de máscara pintada (recusados com aviso); texto e grupos não as aceitam; a Lottie recusa camadas visíveis sem descartá-las; estilos de aparência não as guardam. [Review das camadas de pintura](../../docs/reviews/edisvg-2026-10-17/review-camadas-de-pintura.md).

**Opções e efeitos por linha.** Como no Rive, o ícone de ajustes à esquerda de cada linha abre **Opções** e **Efeitos** (efeitos de caminho). Em Opções ficam o nome da camada (as camadas extras aceitam nome, `paintLayers[].name`; a pintura do próprio objeto aparece como "Contorno do objeto"/"Preenchimento do objeto") e, nos contornos, ponta (reta, arredondada, quadrada) e junção (em ponta, arredondada, chanfrada) em botões com ícone. Mistura (blend), "aplicar transformação" e feather do Rive ainda não existem: precisam de suporte nos players e exportadores. Em Efeitos, **+** adiciona o trim e × o remove. Modo (Sequencial = comprimento total do caminho; Simultâneo = cada contorno), Início, Fim e Deslocamento usam %. O deslocamento é gravado em graus, como antes (100% = 360°). O ícone fica verde quando a linha tem trim.

O trim vale **por linha**: o trim de uma camada extra recorta só aquela cópia (`rig.trims[].layerId`, projeto v25/blueprint v14), e as linhas sem trim próprio continuam com o caminho inteiro. Assim um único caminho com três contornos, cada um com seu trim, desenha mão, braço e ombro. O preenchimento e o contorno do próprio objeto são o mesmo elemento SVG e dividem um único trim, que recorta a forma inteira; para recortar só um contorno, use um contorno extra. Remover uma camada remove o trim dela na mesma ação (desfazer traz os dois de volta). São os mesmos dados do recorte animável do Rig, então start/end/offset de cada trim são canais de Parâmetros; Rig › Restrições edita o trim da forma, com a tolerância. O modo Design mostra os trims no canvas, sem alterar o `d` gravado; durante a edição de vértices o caminho aparece inteiro. Formas (retângulo, círculo etc.) precisam ser convertidas em caminho antes; caminhos com arcos SVG nativos pedem a conversão Bézier, como no Rig. HTML, React, Testar e SVG animado desenham cada cópia no próprio caminho, e o SVG animado amostra um `d` por cópia; a Lottie já recusa camadas visíveis.

## Animação de vértices (29/10/2026)

Como no Rive, os vértices de um caminho podem ser animados. No **Animar**, com uma animação aberta, **Editar vértices** (ou Enter) continua no Animar: arrastar pontos e alças, ou movê-los com as setas, grava uma **chave de vértices** no quadro atual da animação. Uma chave no mesmo quadro é substituída. Entre duas chaves o caminho se move de forma linear, com a curva da chave anterior; antes da primeira e depois da última ele fica parado. O caminho do Design não muda, e o Design continua mostrando o desenho original.

Na timeline, cada caminho animado ganha a linha **"Nome · Vértices"**. As chaves dessa linha se movem, copiam e excluem como as outras, e o diálogo de chave edita quadro e curva. Para mudar o caminho de uma chave, vá ao quadro dela e edite os vértices.

No Animar só se movem pontos e alças. Acrescentar ou excluir pontos, abrir ou fechar o contorno e trocar o tipo de vértice são edições do Design. Enquanto o caminho tiver chaves de vértices, o Design também recusa essas mudanças de topologia, porque as chaves deixariam de corresponder ao caminho. Caminhos já deformados por ossos ou morphs não recebem chaves de vértices: anime-os por eles.

No projeto (v25), as chaves ficam em `artboards[].vertexClips` (uma lista por caminho e animação, com o caminho inteiro em cada chave). Excluir o caminho ou a animação leva as chaves junto; duplicar copia. Ao compilar, cada chave vira um morph do rig com um canal de peso que vale 1 no quadro dela e 0 nas vizinhas, então HTML, React, Testar, vídeo, SVG animado, Lottie e as transições da máquina de estados tocam a animação de vértices sem mudança de formato no runtime. Limites: as chaves contam no limite de 256 morphs por prancheta; curvas que passam de 0–1 (elástico, Bézier com overshoot) são limitadas a 0–1 entre as duas chaves.

## Réguas e guias (30/10/2026)

O canvas tem réguas no topo e à esquerda, nas unidades da prancheta. Elas acompanham o zoom e o pan, e o passo das marcas (1, 2 ou 5 × 10ⁿ) se ajusta para os números não se sobreporem. **Réguas** e **Guias**, na barra do canvas, ou Shift+R e Shift+G, mostram e ocultam cada uma. A preferência fica no editor, não no arquivo.

Arrastar a partir da régua de cima cria uma guia horizontal; da régua da esquerda, uma vertical. A guia mostra a posição enquanto é arrastada e fica em unidades inteiras. Arrastar uma guia a move. Soltá-la de volta sobre a régua, ou fora do palco, a remove. Com a guia focada (Tab), as setas a movem 1 unidade (Shift: 10) e Delete a remove. **Remover guias da prancheta** (paleta de comandos, grupo Exibir) apaga todas. Cada mudança é uma entrada do histórico.

Ao mover objetos, a caixa da seleção encaixa nas guias pela borda ou pelo centro, a até 6 pixels de tela. A guia em que encaixou fica destacada. O encaixe nas guias vale depois da grade, e só no eixo que está se movendo. Guias ocultas não encaixam.

As guias ficam no projeto, por prancheta, em `artboards[].guides` (projeto v25, até 200). Elas só servem ao editor: HTML, React, SVG, Lottie, vídeo e imagens não as desenham. Duplicar a prancheta copia as guias.

## Prancheta ao abrir um projeto (30/10/2026)

Um projeto abre na prancheta padrão. Se ela estiver vazia e outra prancheta tiver objetos, o editor abre na primeira prancheta com objetos, para o arquivo não aparecer em branco. A prancheta padrão salva no projeto não muda. Isso acontecia em projetos cujo desenho foi importado numa prancheta nova enquanto a "Prancheta 1" ficou vazia.

## Excluir um caminho com trim (30/10/2026)

O trim é um efeito da linha de pintura, como no Rive. Ao excluir um caminho (ou o grupo que o contém), seus trims e as chaves animadas deles saem junto, na mesma ação desfazível. Antes, a exclusão falhava com "Trim requer ID único e um caminho local por controlador.". Um binding de lógica ligado ao trim continua sendo uma dependência explícita: o editor pede para removê-lo antes de excluir.

## Imagens de referência no assistente (30/10/2026)

O painel ✧ Assistente aceita até 4 imagens por mensagem: o ícone de imagem ao lado de **Parar** (era o botão **Imagem** até 11/11/2026), Ctrl+V no campo de mensagem ou arrastar para o painel. São aceitos PNG, JPEG, GIF e WebP. Uma imagem com lado maior que 1568 px é reduzida antes do envio, porque os modelos não olham além disso; acima de 3,5 MB vira JPEG. As miniaturas aparecem antes do envio (com × para remover) e na conversa. Dá para mandar só a imagem: o pedido padrão é "Use a imagem anexada como referência.".

A imagem é só referência visual: o assistente recria formas, cores e proporções com as ferramentas de edição, e ela não entra no projeto. As perguntas seguintes da conversa continuam levando as imagens mais recentes (até 4, nas últimas 8 mensagens). Assim, "deixe mais parecido" ainda tem a referência. **Nova conversa**, **Novo projeto** e **Abrir** esquecem as imagens.

O processo principal confere tipo, tamanho e quantidade de novo (`panelImages` em `src/main/engines.js`). O Claude Code recebe as imagens pela entrada padrão em `stream-json`. O Codex recebe arquivos temporários, apagados ao fim da resposta. Os dois caminhos foram conferidos com os clientes instalados (Claude Code 2.1.314 e Codex 0.164.0), que identificaram a cor de uma imagem de teste.

## Atividade do assistente em palavras (31/10/2026)

O painel não lista mais "Ferramenta: get_overview" e "Aplicado: edit_document" a cada chamada. Cada resposta tem uma única linha de atividade em português, com um ponto pulsando: "Pensando…", depois "Lendo o projeto…", "Editando o desenho…", e assim por diante. A linha some enquanto o texto da resposta chega e volta na próxima ferramenta. No fim, se a resposta alterou o projeto, a linha fica como resumo: "3 alterações aplicadas ao projeto · Ctrl+Z desfaz". Uma resposta que só leu o projeto não deixa linha. Os textos ficam em `toolActivity` (`src/shared/aiTools.js`); uma ferramenta nova sem texto próprio aparece como "Consultando o projeto" ou "Trabalhando no projeto", e um teste exige texto próprio para cada ferramenta do editor.

## Ferramentas de objetos (0.4.0)

Em projetos novos ou SVGs importados, o painel de camadas permite adicionar retângulo, círculo, linha e texto. Selecione um objeto para editar preenchimento e contorno (cor hexadecimal ou `none`), espessura, texto e tamanho da fonte. Duplicar (Ctrl+D), excluir (Delete), trazer à frente e enviar ao fundo respeitam os grupos e bloqueios. A ordem muda dentro do mesmo grupo. Todas essas operações participam do histórico e do arquivo de projeto; duplicar grupos gera novos IDs para os descendentes.

Posição, escala e rotação continuam no inspetor. Arrastar/redimensionar no canvas, desenhar paths e criar grupos ainda estão pendentes. Estas ferramentas ainda não estão expostas ao assistente de IA. Suíte: 27 testes; validação visual nativa pendente.


### Edição de caminhos (0.5.1)

Na versão 0.5.3, clique no nome do objeto na hierarquia para renomear diretamente. Enter ou clicar fora confirma; Esc cancela. F2 na linha focada também inicia a edição. O campo de nome foi removido do inspetor; a alteração suporta Desfazer e respeita bloqueios.

A partir da versão 0.5.2, o aplicativo inicia com um documento Sem título em branco, no modo Design. Para continuar um projeto salvo, use Arquivo → Abrir projeto (Ctrl+O); a sessão anterior não é restaurada automaticamente.

O inspetor apresenta quatro botões de tipo de vértice: reto, espelhado, independente e assimétrico. O modo ativo fica destacado; cada botão tem descrição e suporte a teclado.

No desktop, clique em **Design** ou **Editar formas** para disponibilizar os vetores reais do mascote de demonstração. Em um projeto próprio, desenhe uma forma ou importe um SVG. Selecione a forma no canvas ou na hierarquia e pressione **Enter**, dê duplo clique ou use **Editar vértices** no inspetor. Formas primitivas são convertidas em caminhos; a conversão pode ser desfeita.

O painel segue a disposição da prancheta `i0JJ4Q`: hierarquia e animações à esquerda, canvas central, propriedades e opções de vértices à direita e timeline inferior. A hierarquia editável representa os objetos reais do SVG; os nomes e ossos fictícios da demonstração não são usados como objetos editáveis.

Arraste âncoras ou alças Bézier, edite X/Y no inspetor e escolha alças retas, espelhadas, assimétricas ou independentes. Alt durante o arraste desacopla uma alça. Duplo clique próximo de um segmento insere um ponto preservando a curva; os botões do inspetor também inserem e excluem pontos. Delete/Backspace remove o vértice selecionado, setas movem um pixel local (Shift: dez). É possível escolher contornos, abrir/fechar e inverter sua direção. **Concluir**, Enter ou Esc sai da edição; Esc durante um arraste cancela apenas esse arraste.

Cada gesto confirmado gera uma única entrada no histórico. Arrastes cancelados, perda de foco e troca de ferramenta descartam a prévia. Edições respeitam bloqueios dos grupos e são salvas e exportadas como SVG. A conversão preserva IDs, pintura e transformações. Arcos e elipses usam aproximações cúbicas Bézier em segmentos de até 90 graus. Textos não são convertidos em contornos nesta versão. A edição é geométrica; animação independente de vértices, rig e malha continuam fora do escopo implementado.

Referência de interação: [Rive — Edit Vertices](https://rive.app/docs/editor/fundamentals/edit-vertices). Modelo e conversões ficam em `src/shared/pathGeometry.js`; inspetor e gestos em `src/renderer/src/pathEditor.js`, com testes próximos aos módulos. A suíte inclui importação dos caminhos reais do mascote, subdivisão de curvas, gravação/reabertura, histórico, coordenadas sob zoom/rotação e cancelamento de gestos. A versão agora aparece junto à marca EdiSVG para distinguir executáveis antigos. Feche a versão aberta antes de iniciar outra: o bloqueio de instância única pode apenas trazer a janela antiga para frente.

### Ferramentas de desenho

Em um projeto novo ou SVG importado, use **V** para selecionar e arrastar, **R** para retângulo, **O** para círculo, **L** para linha e **T** para inserir texto com um clique. Edite o texto no painel direito. **Shift** mantém proporções iguais ao desenhar; **Esc** cancela o gesto. Cada desenho ou arraste pode ser desfeito com **Ctrl+Z**. Camadas bloqueadas não podem ser movidas.

Use **H** para mover a área de trabalho e **Z** para ampliar (Alt + clique reduz). **Ctrl + roda do mouse** (ou pinça no touchpad) amplia e reduz em torno do ponteiro, de 10% a 800%; o seletor de zoom mostra o valor livre. O botão Centralizar restaura a posição e o zoom. Pan e zoom não alteram a arte exportada.

Na versão 0.4.2, a barra segue o nó `m5eAtQ` do `edisvg.pen`: nove ícones vetoriais extraídos da referência, grupos separados, largura de 56 px, botões de 38 px e ícones de 18 px. **P** ativa a Caneta: clique para segmentos retos, arraste ao criar um ponto para curvas Bézier, pressione Enter para concluir ou clique no primeiro ponto para fechar (mínimo de três pontos). Backspace remove o último ponto; Esc cancela. Caminhos em construção não entram no projeto nem no histórico antes da confirmação.

Osso, Malha e Restrições estão representados conforme o desenho, mas indisponíveis: criação de rig, deformação e IK ainda não existem no motor. O comando Mostrar ossos do canvas permanece uma visualização da demonstração. A barra informa o motivo da indisponibilidade ao receber foco ou clique; não simula uma edição de rig.

A implementação separa a definição e acessibilidade da barra (`toolbar.js`), seus estilos (`toolbar.css`), os ícones exportados (`toolbarIcons.js`), os gestos do canvas (`canvasTools.js`) e a Caneta (`penTool.js`). Operações de criação e movimentação passam por `editScene`, com validação antes de aplicar o novo estado. Testes próximos aos módulos cobrem caminhos, atalhos, disponibilidade, histórico, cancelamento e descarte de ouvintes. O smoke test desktop verifica também a ordem e as dimensões da barra. Sua execução visual permanece pendente neste ambiente devido à restrição de acesso do sandbox do Windows aos binários Electron.

### Preparação reproduzível das artes enviadas em 31/10/2026

Os scripts `scripts/prepare-speaking-art.mts` e `scripts/prepare-open-chest-art.mts` são
preparações específicas para o acervo autorizado do Sistema Zero, não conversores universais.
Executar com `node --import tsx <script> <fonte.edisvg> <pasta-nova-de-saida>`, a partir deste
pacote. Eles usam parseProject e executeDocumentTransaction, preservam o original e escrevem
uma variante editável e a proveniência. A saída não é o arquivo final para uma aplicação.
Abra a variante e exporte por Animação para web, ou use o qualificador do exportador.

A fala deriva das formas da boca da saudação e controla a entrada booleana falando. Pausar
fecha a boca; não é sincronização fonética. O baú aberto seleciona o estado Aberto da máquina
Baú já existente no projeto. Não se desenha uma segunda versão nem se modifica a abertura
interativa. Arquivos existentes nunca são sobrescritos. Os originais e derivados permanecem
no repositório consumidor com hashes; não embutir esse acervo no instalador do editor.


### Conferir o caminho nativo da exportação web

`pnpm --filter @informach/edisvg qualify:web-native <fonte-absoluta.edisvg> <pasta-absoluta-nova>`
abre um build Electron de desenvolvimento com perfil e licença efêmeros, usando o harness oficial.
O seletor é controlado; menu, renderer, IPC, validação e escrita atômica são reais. O ensaio
exporta ZIP e arte, confere os formatos, preserva o original e grava um recibo e uma captura.
Não comprova o diálogo nativo de arquivos nem o instalador publicado.

Em 14/11/2026, o ensaio passou com a fixture `01-formas-v2.edisvg` e limpeza sem falhas.
