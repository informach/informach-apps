import { ZodError } from "zod";
import { AppError } from "@/lib/errors";
import { avisarMudanca } from "~/banco/banco";

export type ActionResult<T> = { ok: true; data: T } | { ok: false; error: string; code: string };

/**
 * O `runAction` do app web, sem servidor: o mesmo formato de resposta, para as telas web
 * funcionarem sem mudança. Depois de gravar, avisa as telas abertas para recarregar (o papel do
 * `revalidatePath`).
 */
export async function executarAcao<T>(
  operacao: () => Promise<T>,
  { recarregar = true }: { recarregar?: boolean } = {},
): Promise<ActionResult<T>> {
  try {
    const data = await operacao();
    if (recarregar) avisarMudanca();
    return { ok: true, data };
  } catch (erro) {
    if (erro instanceof AppError) return { ok: false, error: erro.message, code: erro.code };
    if (erro instanceof ZodError)
      return {
        ok: false,
        error: erro.issues[0]?.message ?? "Confira os campos e tente novamente.",
        code: "INPUT",
      };
    console.error(erro);
    return {
      ok: false,
      error: "Não foi possível concluir. Tente novamente.",
      code: "UNEXPECTED",
    };
  }
}
