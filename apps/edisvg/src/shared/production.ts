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
  guests: z
    .array(
      z.strictObject({
        actor: id,
        targets: z.record(z.enum(mouths), id),
        lines: z
          .array(z.strictObject({ from: z.int().nonnegative(), to: z.int().positive() }))
          .min(1)
          .max(128),
      }),
    )
    .max(12)
    .optional(),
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
  const guests = p.guests ?? [];
  const cast = [p.speaker, ...guests.map((v) => v.actor)];
  if (new Set(cast).size !== cast.length) throw Error("Locutor repetido.");
  const turns = guests.flatMap((v) => v.lines).sort((a, b) => a.from - b.from);
  if (
    turns.some(
      (v, i) => v.from >= v.to || v.to > clip.frames + 1 || v.from < (turns[i - 1]?.to ?? 0),
    )
  )
    throw Error("Falas simultâneas ou fora da aula.");
  const ids = [p.targets, ...guests.map((v) => v.targets)].flatMap((v) => Object.values(v));
  if (new Set(ids).size !== mouths.length * cast.length || ids.some((n) => !nodes.has(n)))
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
export function speakingTracks(p: Production, fps: number, frames: number) {
  const changes = mouthChanges(p.phones, fps, frames, p.overrides);
  if (!p.guests?.length) return poseTracks(p.targets, changes);
  const turns = p.guests
    .flatMap((g) => g.lines.map((v) => ({ ...v, actor: g.actor })))
    .sort((a, b) => a.from - b.from);
  const times = [
    ...new Set([...changes.map((c) => c.frame), ...turns.flatMap((t) => [t.from, t.to])]),
  ]
    .filter((f) => f <= frames)
    .sort((a, b) => a - b);
  let c = 0,
    t = 0;
  const events = times.map((frame) => {
    while (changes[c + 1] && changes[c + 1]!.frame <= frame) c++;
    while (turns[t] && turns[t]!.to <= frame) t++;
    const cur = turns[t];
    return {
      frame,
      pose: changes[c]!.pose,
      actor: cur && cur.from <= frame ? cur.actor : p.speaker,
    };
  });
  return [{ actor: p.speaker, targets: p.targets }, ...p.guests].flatMap((g, i) => {
    const tracks = poseTracks(
      g.targets,
      events.map((e) => ({ frame: e.frame, pose: e.actor === g.actor ? e.pose : "rest" })),
    );
    if (i) for (const track of tracks) for (const key of track.keys) key.id += "-g" + i;
    return tracks;
  });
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
  const tracks = speakingTracks(p, clip.fps, clip.frames);
  const targets = new Set(tracks.map((t) => t.targetId));
  clip.tracks = [
    ...clip.tracks.filter((t) => t.property !== "opacity" || !targets.has(t.targetId)),
    ...tracks,
  ];
}
