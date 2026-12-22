import { z } from "zod";
/** Independent version from the live link. One source for voice in each composition. */
export const lessonMediaSchema = z.strictObject({
  version: z.literal(1),
  course: z.string().regex(/^[a-z0-9-]+$/),
  clip: z.string().regex(/^[a-z0-9-]+$/),
  source: z.literal("edisvg"),
  duration: z.number().positive().max(3600),
  fps: z.int().min(1).max(60),
  width: z.int().min(16).max(3840),
  height: z.int().min(16).max(3840),
  media: z.discriminatedUnion("kind", [
    z.strictObject({
      kind: z.literal("full"),
      video: z.literal("aula.mp4"),
      voice: z.literal("embedded"),
    }),
    z.strictObject({
      kind: z.literal("overlay"),
      video: z.literal("ator.webm"),
      voice: z.literal("voz.wav"),
    }),
  ]),
});
export type LessonMedia = z.infer<typeof lessonMediaSchema>;
