import { z } from "zod";
import { aiFailure, jsonUtf8, withAiRouteGuards } from "@/features/ai/_shared";
import { parseSubjectsFromImage } from "@/features/ai/parse-subjects-image-service";
import { aiCostAcceptanceSchema } from "@/features/notices/schemas";
import { logger } from "@/lib/logger";
import { RequestBodyTooLargeError, readJsonWithSizeLimit } from "@/lib/request-size";

export const runtime = "nodejs";
// gpt-4o vision pode levar 15–45s pra imagens densas. Default Railway/Vercel
// é 10s — sem este override o request morre antes da IA responder.
export const maxDuration = 60;

// Base64 inflates ~33%; 5 MB raw ≈ 7 MB string + data URL prefix. Margem
// pequena (8 MB chars) pra uma JPEG legítima de 5 MB caber.
// Uma função na Vercel aceita até 4,5 MB de corpo. A foto já chega reduzida
// (lado maior de 1280 px), bem abaixo disso; o teto só barra o anormal.
const MAX_DATA_URL_CHARS = 4_000_000;
const MAX_IMAGE_REQUEST_BYTES = MAX_DATA_URL_CHARS + 1024;

const requestSchema = z.object({
  profileId: z.string().uuid(),
  acceptedCost: aiCostAcceptanceSchema,
  imageDataUrl: z
    .string()
    .max(MAX_DATA_URL_CHARS)
    .regex(/^data:image\/(jpeg|png|webp);base64,/, "Formato de imagem não suportado"),
});

export async function POST(request: Request): Promise<Response> {
  const guard = await withAiRouteGuards({ request, errorScope: "agenda.parse_image" });
  if (!guard.ok) return guard.response;
  const { userId } = guard;

  let input: z.infer<typeof requestSchema>;
  try {
    const json = await readJsonWithSizeLimit(request, MAX_IMAGE_REQUEST_BYTES);
    const parsed = requestSchema.safeParse(json);
    if (!parsed.success) {
      return jsonUtf8({ code: "INVALID_IMAGE" }, { status: 400 });
    }
    input = parsed.data;
  } catch (err) {
    if (err instanceof RequestBodyTooLargeError) {
      return jsonUtf8({ code: "IMAGE_TOO_LARGE" }, { status: 413 });
    }
    logger.warn({ userId, error: "AI_REQUEST_FAILED" }, "agenda.parse_image.parse_failed");
    return jsonUtf8({ code: "INVALID_IMAGE" }, { status: 400 });
  }

  try {
    const result = await parseSubjectsFromImage({ actor: guard.actor, ...input });
    if (!result.isValidInput) {
      return jsonUtf8({
        isValidInput: false,
        reason: result.reason ?? "Não consegui identificar matérias nesta imagem.",
      });
    }
    return jsonUtf8({
      isValidInput: true,
      subjects: result.subjects,
    });
  } catch (err) {
    logger.error({ userId, error: "AI_REQUEST_FAILED" }, "agenda.parse_image.failed");
    return aiFailure(err, "PARSE_FAILED");
  }
}
