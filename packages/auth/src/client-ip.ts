import { getIP } from "better-auth/api";

/**
 * De onde sai o endereço de quem fez o pedido. É a regra do limite de
 * tentativas do Better Auth (`advanced.ipAddress` em `createAuth`) e de quem
 * mais conta tentativas por endereço (`.rateLimit` das server actions e as
 * rotas dos apps): duas regras dariam dois contadores para a mesma pessoa.
 *
 * Na Vercel (desde dezembro de 2026) o caminho é visitante → borda da Vercel →
 * função, com o Cloudflare só no DNS, sem proxy. A borda reescreve
 * `X-Real-IP` e `X-Forwarded-For` com o endereço de quem conectou, então
 * ninguém o falsifica. IPv6 chega como está, e o Better Auth agrupa por /64,
 * uma casa por contador. **O proxy do Cloudflare (nuvem laranja) não pode
 * voltar na frente da Vercel**: o `X-Real-IP` passaria a ser o endereço do
 * Cloudflare, e todo mundo cairia num contador só.
 *
 * `CF-Connecting-IP` e o `0.0.0.0` confiável vêm da época do Railway atrás do
 * Cloudflare, quando a borda dele registrava `0.0.0.0` para quem chegava por
 * IPv6. Na Vercel o `X-Real-IP` sempre vem preenchido, então um
 * `CF-Connecting-IP` forjado nunca é lido. O `X-Forwarded-For` padrão do Better
 * Auth não entra: com mais de um endereço e sem proxy confiável, o Better Auth
 * descarta o valor.
 *
 * As faixas do Cloudflare não entram como confiáveis de propósito: WARP e o
 * Retransmissão Privada do iCloud saem por elas, e quem usa os dois voltaria
 * a dividir um contador só.
 */
export const CLIENT_IP_ADDRESS = {
  ipAddressHeaders: ["x-real-ip", "cf-connecting-ip"],
  trustedProxies: ["0.0.0.0/32"],
};

/**
 * O endereço do pedido pela mesma regra do Better Auth. `null` quando nenhum
 * cabeçalho traz um endereço; em desenvolvimento e teste, `127.0.0.1`.
 */
export function clientIpFromHeaders(headers: Headers): string | null {
  return getIP(headers, { advanced: { ipAddress: CLIENT_IP_ADDRESS } });
}
