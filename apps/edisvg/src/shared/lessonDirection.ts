import { evaluateTrack, type Motion, type Track } from "@informach/edi-motion";
import { armPose, focusBox, gestures } from "@informach/edi-motion/acting";
import { z } from "zod";
import { validateProduction } from "./production";
import type { Artboard } from "./project";
import { flattenScene } from "./scene.js";

const interval = { from: z.int().nonnegative(), to: z.int().positive() };
export const gestureCommand = z.strictObject({
  type: z.literal("lesson-gesture"),
  ...interval,
  actor: z.string().regex(/^[a-z0-9-]{1,80}$/),
  pose: z.enum(gestures),
});
export const shotCommand = z.strictObject({
  type: z.literal("lesson-shot"),
  ...interval,
  zoom: z.number().min(1).max(4),
  box: z.strictObject({
    x: z.number(),
    y: z.number(),
    width: z.number().positive(),
    height: z.number().positive(),
  }),
});

export function directLesson(
  board: Artboard,
  animations: Motion["animations"],
  c: z.infer<typeof gestureCommand> | z.infer<typeof shotCommand>,
) {
  if (!board.production) throw Error("A prancheta não tem uma aula.");
  const clip = validateProduction(board, animations);
  if (c.from >= c.to || c.to > clip.frames + 1) throw Error("Selecione um intervalo da animação.");
  const rows = flattenScene(board.scene);
  function replace(name: string, property: Track["property"], value: number) {
    const matches = rows.filter((r) => r.node.name === name);
    const r = matches[0];
    if (!r || matches.length !== 1 || r.locked)
      throw Error("Peça ausente, repetida ou bloqueada: " + name);
    const node = r.node;
    const old = clip.tracks.find((t) => t.targetId === node.id && t.property === property);
    const track: Track = old ?? {
      id: "track-" + crypto.randomUUID(),
      targetId: node.id,
      property,
      keys: [],
    };
    const keys: Track["keys"] = track.keys.filter((k) => k.frame < c.from || k.frame >= c.to);
    const add = (frame: number, v: number) =>
      keys.push({
        id: "key-" + crypto.randomUUID(),
        frame,
        value: v,
        easing: "hold",
      });
    // Preserve the original interpolation at every integer frame adjacent to the edit.
    const before = track.keys.filter((k) => k.frame < c.from).at(-1);
    const after = track.keys.find((k) => k.frame >= c.to);
    const sample = (f: number) => {
      const original = old ? evaluateTrack(old, f) : node.transform[property];
      if (original === undefined) throw Error("Transformação ausente em " + name);
      return original;
    };
    if (c.from > 0) {
      if (!before) add(0, sample(0));
      else if (before.frame < c.from - 1) {
        for (let f = Math.floor(before.frame) + 1; f < c.from; f++) add(f, sample(f));
      }
    }
    add(c.from, value);
    if (c.to <= clip.frames) {
      if (!after) add(c.to, sample(c.to));
      else for (let f = c.to; f < after.frame; f++) add(f, sample(f));
    }
    if (keys.length > 10000) throw Error("Divida a animação em trechos menores.");
    track.keys = keys.sort((a, b) => a.frame - b.frame);
    if (!old) clip.tracks.push(track);
  }
  if (c.type === "lesson-shot") {
    const camera = rows.find((r) => r.node.name === "Câmera")?.node;
    if (!camera || camera.transform.px !== 960 || camera.transform.py !== 540)
      throw Error("O plano precisa de uma câmera Full HD com pivô central.");
    const view = focusBox(c.box, c.zoom);
    if (view.captionOverlap)
      throw Error("O alvo invade as legendas. Reposicione ou reduza o alvo.");
    replace("Câmera", "x", view.x);
    replace("Câmera", "y", view.y);
    replace("Câmera", "sx", view.scale);
    replace("Câmera", "sy", view.scale);
  } else {
    for (const side of ["d", "e"] as const) {
      const hasPalm = rows.some((r) => r.node.name === c.actor + "-palma-" + side);
      const arm = rows.find((r) => r.node.name === c.actor + "-braco-" + side);
      const pose = armPose(c.pose, side, hasPalm ? arm?.node.transform.px : undefined, c.actor);
      if (hasPalm && pose.palmRotation !== undefined)
        replace(c.actor + "-palma-" + side, "rotation", pose.palmRotation);
      replace(c.actor + "-braco-" + side, "rotation", pose.shoulder);
      replace(c.actor + "-antebraco-" + side, "rotation", pose.elbow);
      for (const hand of ["point", "present", "alto", "open", ...(hasPalm ? ["palma"] : [])])
        replace(c.actor + "-" + hand + "-" + side, "opacity", Number(hand === pose.hand) * 100);
    }
  }
}
