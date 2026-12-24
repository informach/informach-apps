# Backup lógico agendado e restauração do arquivo guardado

Em especificação, sem bucket, serviço ou agenda criados. Continuação autorizada
do alfa e da prova de restauração; não executar carga, builds ou testes nesta
máquina. O ensaio lógico real de 15/11 passou; o snapshot agendado do provedor
continua sem mecanismo de cópia independente suportado. Não substituir essa
pendência por uma alegação falsa de restauração do snapshot.

## Resultado a entregar

Um job no projeto Railway existente guarda um backup lógico em armazenamento
privado e restaura o objeto baixado desse arquivo em um PostgreSQL descartável.
Não restaurar sobre a origem, reiniciar o Postgres compartilhado, trocar imagem
ou habilitar PITR para testar. A origem permanece somente para leitura; nenhuma
migration, seed ou conexão do destino usa as credenciais da origem. A política
inicial a homologar é diária, com sete arquivos completos recentes; sua janela
de recuperação não é PITR nem RPO/RTO contratual. Medir custo e duração reais.

O PostgreSQL é compartilhado. O arquivo contém os mesmos domínios do ensaio
integral anterior, portanto fica privado no Railway. Nenhum dump, inventário
com fingerprints, credencial ou conteúdo real entra no GitHub, chat ou log.
Os testes remotos usam somente dados sintéticos e armazenamento isolado.

## Contratos de arquivo e retenção

- Reusar a captura repetível e somente de leitura de `ensaiar.ts`, com inventário,
  funções nativas e PostgreSQL/Node fixados na imagem já homologada. Separar os
  componentes nativos para reutilização, preservando o ensaio sem arquivo.
- O arquivador usa cliente S3 mantido e versão fixada. Não escrever um assinador
  próprio nem atualizar dependências existentes como efeito lateral. Conferir
  suporte do bucket, TLS, limites, abortos e checksum no serviço real.
- Bucket dedicado, sem acesso público. Segredos por referência no Railway;
  configuração no build nunca recebe URL de banco ou chaves. Recursos novos
  têm nome próprio, região, uma réplica e teto de CPU/memória explícitos.
- Nome gerado pelo servidor por data/UUID dentro do prefixo do job, sem nomes de
  famílias, destinos arbitrários ou sobrescrita. Arquivo/manifesto privado com
  versão, origem técnica, instante do snapshot, tamanho e digest do arquivo.
- Gravar, baixar em outro arquivo temporário e conferir bytes/digest; restaurar
  essa cópia baixada, não reutilizar o dump original como prova de recuperação.
  Confirmar o manifesto somente depois da restauração/comparação e da limpeza.
- Limitar disco, tamanho, tempo e páginas. Não aceitar tamanho declarado pelo
  remetente como limite do leitor. Falha do envio, leitura, restore, auditoria
  técnica ou limpeza produz saída de erro e monitoração; nada de sucesso parcial.
- Somente remover arquivos antigos identificados por manifestos próprios,
  válidos e confirmados, após novo backup concluído. Preservar ao menos os dois
  mais recentes. Não apagar por nome genérico, prefixo alheio ou leitura falha.
  Arquivos incompletos ficam identificados e exigem política própria de limpeza.

## Armazenamento e sigilo

A documentação atual do Railway informa endpoint `https://t3.storageapi.dev`,
URLs virtuais por bucket e ausência de SSE, versionamento, object lock e
lifecycle de bucket. Não presumir esses recursos. Confirmar o endpoint e estilo
nas credenciais do recurso efetivo, sem imprimir valores.

O dump e o inventário devem ser cifrados no cliente antes do envio, com
AES-256-GCM autenticado, nonce aleatório e contexto ligado à operação/tipo.
Chaves ficam fora do bucket e do código, identificadas por versão; rotação não
elimina a chave necessária a arquivos ainda retidos. Custódia e recuperação da
chave são parte da homologação, não uma variável que se pode perder no redeploy.
Não enviar dados, chaves ou credenciais de produção ao GitHub. Fixture local
no executor pode simular transporte adversarial; provar também o SDK contra
bucket separado usando exclusivamente dados sintéticos.

Cliente em pesquisa: AWS SDK v3 `3.1153.0`, documentado no Context7. Ainda não
adicionado ao manifest/lockfile. Downloads precisam ser lidos em fluxo com teto
e cancelamento real; `Content-Length` não substitui a contagem dos bytes lidos.
Todo stream é consumido ou cancelado, e todo cliente/socket é fechado.

Fontes: [buckets Railway](https://docs.railway.com/storage-buckets#s3-compatibility)
e [cliente/streams do SDK](https://github.com/aws/aws-sdk-js-v3/blob/v3.1153.0/supplemental-docs/EFFECTIVE_PRACTICES.md).

## Sequência de implementação e verificação

1. Ler APIs atuais do SDK/S3 do Railway, escolher dependência necessária fixada
   e revisar manifests/lockfile. Isolar teste de contrato do armazenador com
   S3 compatível real no GitHub; não testar um mock da própria implementação.
2. Implementar configuração e contratos de chaves/manifestos/limites. Testar
   rejeição de origem externa, endpoint não permitido, caminho alheio, arquivo
   grande, conteúdo alterado com mesmo tamanho e respostas de rede incompletas.
3. Extrair apenas a rotina nativa necessária do ensaio e integrar arquivo remoto.
   Provar captura → upload → download → restore → comparação → limpeza no
   contêiner GitHub. Comprovar que falha da restauração nunca publica sucesso
   e que a falha de retenção não apaga a última cópia recuperável.
4. Revisar IaC e imagem, com serviço/cron desabilitados até os gates. Conferir
   consumidores do tooling e todos os gates atingidos; não enviar dados reais
   ou conexão de produção aos executores GitHub.
5. Preparar recurso de arquivo privado e job limitado no Railway. Rodar o mesmo
   binário homologado; conferir inventário, fonte, configuração, temporários,
   código de saída e bytes armazenados. Registrar apenas contagens/tempos.
6. Conferir uma execução disparada pelo agendador e restauração de arquivo já
   guardado. Disparo manual ou deploy inicial não comprova agenda. Se usar janela
   de prova curta, medir execuções e depois fixar a agenda diária; não deixar
   um ensaio periódico frequente ativo por esquecimento.
7. Conferir alertas, política/retensão remota, custo exclusivo e prontidão dos
   produtos após a execução. Atualizar operação/estado, sem anunciar snapshot
   do provedor, PITR, alta disponibilidade, capacidade ou venda concluídos.

Falhas da origem continuam sem alteração de dados. Destino não abre domínio,
proxy ou porta TCP: somente socket Unix no contêiner, como no ensaio aprovado.
Restauração/comparação elimina temporários ao terminar; a retenção remota não
pode apagar o histórico financeiro ou conteúdo compartilhado do banco.
