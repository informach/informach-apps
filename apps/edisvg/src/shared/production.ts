import type { Motion } from "@informach/edi-motion";
import { mouthChanges, mouths, poseTracks } from "@informach/edi-motion/acting";
import { z } from "zod";
import type { Artboard } from "./project";
import { flattenScene } from "./scene.js";

const id = z.string().regex(/^[\w-]{1,110}$/);
const time = z.number().min(0).max(3600);
const interval = z
  .strictObject({ start: time, end: time, text: z.string().min(1).max(1024) })
  .refine((v) => v.end > v.start);
const span = { from: z.int().min(0), to: z.int().positive(), pose: z.enum(mouths) };
export const productionSchema = z.strictObject({
  version: z.literal(1),
  course: id,
  clip: id,
  animationId: id,
  speaker: id,
  profile: z.strictObject({
    area: id,
    band: id,
    role: id,
    palette: id,
    revision: id,
    colors: z.record(id, z.string().max(120)),
    fonts: z.array(z.string().max(100)).max(12),
  }),
  audio: z
    .string()
    .min(4)
    .max(12000000)
    .regex(/^[a-zA-Z0-9+/]+=*$/),
  format: z.enum(["mp3", "wav"]),
  duration: time.positive(),
  source: id,
  words: z.array(interval).min(1).max(7000),
  phones: z.array(interval).min(1).max(30000),
  targets: z.record(z.enum(mouths), id),
  overrides: z.array(z.strictObject(span)).max(2000),
});
export type Production = z.infer<typeof productionSchema>;
export const mouthCommand = z.strictObject({
  type: z.literal("lesson-mouth"),
  ...span,
  reset: z.boolean().optional(),
});
export function validateProduction(board: Artboard, animations: Motion["animations"]) {
  const p = board.production!;
  const clip = animations.find((a) => a.id === p.animationId);
  if (!clip || Math.abs(clip.frames / clip.fps - p.duration) > 1 / clip.fps + 0.001)
    throw Error("Duração incompatível com a voz.");
  const nodes = new Set(flattenScene(board.scene).map(({ node }) => node.id));
  const ids = Object.values(p.targets);
  if (new Set(ids).size !== mouths.length || ids.some((n) => !nodes.has(n)))
    throw Error("O rosto perdeu uma pose de boca.");
  for (const rows of [p.words, p.phones]) {
    let end = 0;
    for (const row of rows) {
      if (row.start < end - 0.001 || row.end > p.duration + 0.05)
        throw Error("Tempo de voz inválido.");
      end = row.end;
    }
  }
  let last = 0;
  for (const edit of p.overrides) {
    if (edit.from < last || edit.to <= edit.from || edit.to > clip.frames + 1)
      throw Error("Intervalo de boca inválido.");
    last = edit.to;
  }
  return clip;
}
export function editMouth(
  board: Artboard,
  animations: Motion["animations"],
  command: z.infer<typeof mouthCommand>,
) {
  const { from, to, pose, reset } = command;
  const p = board.production;
  if (!p) throw Error("A prancheta não tem narração.");
  const clip = validateProduction(board, animations);
  if (from >= to || to > clip.frames + 1) throw Error("Selecione quadros da fala.");
  p.overrides = p.overrides.flatMap((e) =>
    e.to <= from || e.from >= to
      ? [e]
      : [
          ...(e.from < from ? [{ ...e, to: from }] : []),
          ...(e.to > to ? [{ ...e, from: to }] : []),
        ],
  );
  if (!reset) p.overrides.push({ from, to, pose });
  p.overrides.sort((a, b) => a.from - b.from);
  const targets = new Set(Object.values(p.targets));
  const tracks = poseTracks(p.targets, mouthChanges(p.phones, clip.fps, clip.frames, p.overrides));
  clip.tracks = [
    ...clip.tracks.filter((t) => t.property !== "opacity" || !targets.has(t.targetId)),
    ...tracks,
  ];
}
