import { stream } from "@/features/pareamento/rotas";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";
/** O fluxo fecha sozinho em 280 s (`streamSse`); a função precisa durar até lá. */
export const maxDuration = 300;
export function GET(request: Request) {
  return stream(request);
}
