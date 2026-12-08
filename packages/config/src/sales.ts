/**
 * Venda pausada em todos os produtos, por decisão da titular em 08/12/2026.
 *
 * Os apps rodam no plano Hobby da Vercel, que só admite uso pessoal e não
 * comercial: os únicos usuários são a própria casa. Com a constante ligada,
 * nenhum app abre compra nova (assinatura, recarga ou troca de plano), e as
 * telas trocam preço e botão de assinar por `SALES_PAUSED_TEXT`. O que já
 * existe continua: consulta, cancelamento, portal do Stripe e as rotinas de
 * manutenção.
 *
 * É constante, não variável de ambiente, de propósito: vale igual no servidor,
 * no navegador e no site estático, e retomar a venda é uma decisão registrada
 * num commit (junto com a mudança de plano da Vercel).
 */
export const SALES_PAUSED = true;

/** Rótulo curto, no lugar do preço. */
export const SALES_PAUSED_LABEL = "Venda pausada";

/** Frase completa, no lugar do botão de assinar. */
export const SALES_PAUSED_TEXT =
  "A venda está pausada por enquanto. Quem já usa continua usando normalmente.";
