/** Portable scene -> EdiAula project. No upload, no replacement of an existing edit. */

import { execFileSync } from "node:child_process";
import { readFileSync, statSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { lessonMediaSchema } from "../../../../packages/edi-link/src/lesson.ts";
import { projectSchema } from "../../src/shared/project-schema.ts";
export function importar(folder: string, portable = false) {
  const path = resolve(folder);
  const spec = lessonMediaSchema.parse(JSON.parse(readFileSync(join(path, "origem.json"), "utf8")));
  const { media, width, height, fps, duration } = spec;
  const now = Date.now();
  const assets = [media.video, ...(media.kind === "overlay" ? [media.voice] : [])].map(
    (name, i) => {
      const file = join(path, name);
      const probe = JSON.parse(
        execFileSync(
          "ffprobe",
          ["-v", "error", "-show_streams", "-show_format", "-of", "json", file],
          { encoding: "utf8" },
        ),
      );
      const video = probe.streams.filter((s: { codec_type: string }) => s.codec_type === "video");
      const sound = probe.streams.filter((s: { codec_type: string }) => s.codec_type === "audio");
      const [num, den] = String(video[0]?.avg_frame_rate).split("/").map(Number);
      if (!i && (!num || !den || !Number.isFinite(num / den) || Math.abs(num / den - fps) > 0.01))
        throw Error("Taxa de quadros incompatível: " + name);
      if (
        video.length !== Number(i === 0) ||
        sound.length !== Number(media.kind === "full" || i === 1) ||
        (!i && (video[0].width !== width || video[0].height !== height)) ||
        [...video, ...sound].some(
          (s) =>
            s.duration &&
            s.duration !== "N/A" &&
            Math.abs(Number(s.duration) - duration) > 1 / fps + 0.01,
        ) ||
        !Number.isFinite(+probe.format.duration) ||
        Math.abs(+probe.format.duration - duration) > 1 / fps + 0.01
      )
        throw Error("Mídia incompatível ou voz duplicada: " + name);
      return {
        id: "asset-" + i,
        name,
        path: portable ? "./" + name : file,
        kind: i ? "audio" : "video",
        width: i ? 0 : width,
        height: i ? 0 : height,
        fps: i ? 0 : fps,
        duration,
        hasVideo: !i,
        hasAudio: sound.length === 1,
        size: statSync(file).size,
        proxyStatus: "none",
      };
    },
  );
  const project = projectSchema.parse({
    version: 1,
    id: crypto.randomUUID(),
    createdAt: now,
    updatedAt: now,
    name: spec.clip,
    course: spec.course,
    settings: { width, height, fps },
    assets,
    tracks: assets.map((a, i) => ({
      id: "track-" + i,
      name: i ? "Voz" : "Aula",
      kind: a.kind,
      muted: false,
      hidden: false,
      locked: false,
    })),
    clips: assets.map((a, i) => ({
      id: "clip-" + i,
      assetId: a.id,
      trackId: "track-" + i,
      start: 0,
      in: 0,
      duration,
      volume: 1,
    })),
  });
  writeFileSync(join(path, spec.clip + ".ediaula"), JSON.stringify(project), { flag: "wx" });
}
if (process.argv[2] && process.argv[1]?.endsWith("importar-vetorial.ts"))
  importar(process.argv[2], process.argv.includes("--portable"));
