/**
 * Quanto esperar, em segundos, para abrir uma conexão com o Postgres.
 *
 * O banco de produção é o Neon no plano gratuito, que dorme depois de 5 minutos
 * sem uso e acorda na primeira conexão. Quase sempre acorda em poucos segundos,
 * mas às vezes passa de 10 s; com o teto antigo de 10 s, a primeira conexão de
 * cada função falhava (em 12/2026, horas inteiras de `ops.job_runs` ficaram sem
 * registro enquanto as rotinas, já com o banco acordado, rodavam normalmente).
 * 30 s cobre o despertar e fica longe do teto de 300 s de uma função na Vercel.
 */
export const CONNECT_TIMEOUT_SECONDS = 30;
