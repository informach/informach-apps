/**
 * Teto do anexo de um recado, medido nos bytes decodificados.
 *
 * Quem manda é o pedido inteiro: uma função na Vercel aceita até 4,5 MB de
 * corpo, e o anexo viaja em base64, que infla o arquivo em um terço. 3 MB de
 * arquivo viram cerca de 4 MB de texto, e o resto do pedido (texto do recado,
 * páginas, orçamento) cabe na sobra. Foto maior que isso é reduzida no
 * aparelho antes de subir; PDF maior é recusado com a mensagem do limite.
 */
export const NOTICE_ATTACHMENT_MAX_BYTES = 3 * 1024 * 1024;
/** O mesmo limite, como a pessoa lê na tela. */
export const NOTICE_ATTACHMENT_MAX_LABEL = "3 MB";
/** O `dataUrl` de um anexo no teto: base64 de 3 MB mais o prefixo. */
export const NOTICE_ATTACHMENT_MAX_DATA_URL_CHARS = 4_200_000;
/** Corpo de `/api/recados/parse`: anexo, texto (até 16 mil caracteres) e campos. */
export const NOTICE_PARSE_MAX_REQUEST_BYTES = 4_450_000;
