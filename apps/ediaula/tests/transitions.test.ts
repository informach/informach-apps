import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { filterScriptOption } from "../src/main/ffmpeg-arguments.ts";
import { buildExportPlan } from "../src/shared/exportPlan.ts";
import { type DerivedClip, withTransitions } from "../src/shared/transitions.ts";
import type { Asset, Project } from "../src/shared/types.ts";

const require = createRequire(import.meta.url);
const FFMPEG: string = require("ffmpeg-static");
const FILTER_SCRIPT_OPTION = await filterScriptOption(FFMPEG);

const video = (id: string, path: string, duration: number): Asset => ({
  id,
  name: id,
  path,
  kind: "video",
  duration,
  width: 640,
  height: 360,
  fps: 30,
  hasVideo: true,
  hasAudio: true,
  size: 1,
  proxyStatus: "none",
});

function project(a: string, b: string, kind: "dissolve" | "black", inA = 0): Project {
  return {
    version: 1,
    id: "p",
    name: "x",
    createdAt: 0,
    updatedAt: 0,
    settings: { width: 640, height: 360, fps: 30 },
    assets: [video("A", a, 4), video("B", b, 4)],
    tracks: [{ id: "t", kind: "video", name: "Tela", muted: false, hidden: false, locked: false }],
    clips: [
      { id: "a", assetId: "A", trackId: "t", start: 0, in: inA, duration: 2, volume: 1 },
      {
        id: "b",
        assetId: "B",
        trackId: "t",
        start: 2,
        in: 0,
        duration: 2,
        volume: 1,
        transition: { kind, duration: 1 },
      },
    ],
  };
}

test("dissolve: the outgoing clip runs past the cut, picture only, fading over the next one", () => {
  const p = withTransitions(project("a.mp4", "b.mp4", "dissolve"));
  const a = p.clips.find((c) => c.id === "a") as DerivedClip;
  assert.equal(a.tail, 1);
  assert.equal(a.duration, 3);
  assert.equal(a.fadeOut, 1);
  assert.ok(a.drawAfter);
  // Without extra picture in the source (A ends at its last frame), the tail holds that frame
  // (the export pads the stream with it) instead of turning into a dip to black.
  const q = withTransitions(project("a.mp4", "b.mp4", "dissolve", 2));
  const a2 = q.clips.find((c) => c.id === "a") as DerivedClip;
  const b2 = q.clips.find((c) => c.id === "b")!;
  assert.equal(a2.tail, 1);
  assert.equal(b2.fadeIn, undefined);
});

test("export: halfway through a dissolve both scenes are mixed, and the sound of A stops at the cut", {
  timeout: 60_000,
}, () => {
  const dir = mkdtempSync(join(tmpdir(), "ediaula-tr-"));
  const a = join(dir, "a.mp4");
  const b = join(dir, "b.mp4");
  for (const [path, color] of [
    [a, "red"],
    [b, "blue"],
  ])
    execFileSync(FFMPEG, [
      "-y",
      "-v",
      "error",
      "-f",
      "lavfi",
      "-i",
      `color=c=${color}:s=640x360:r=30:d=4`,
      "-f",
      "lavfi",
      "-i",
      "sine=d=4",
      "-c:v",
      "libx264",
      "-preset",
      "ultrafast",
      "-pix_fmt",
      "yuv420p",
      "-c:a",
      "aac",
      "-shortest",
      path,
    ]);
  const p = project(a, b, "dissolve");
  const out = join(dir, "out.mp4");
  const plan = buildExportPlan(p, {
    outPath: out,
    width: 640,
    height: 360,
    fps: 30,
    videoBitrate: 2000,
    normalizeLoudness: false,
    encoder: "x264",
  });
  assert.match(plan.filter, /atrim=start=0:end=2,asetpts/, "audio of A trimmed to the real cut");
  const script = join(dir, "f.txt");
  writeFileSync(script, plan.filter);
  execFileSync(FFMPEG, [
    "-y",
    "-v",
    "error",
    ...plan.inputArgs,
    FILTER_SCRIPT_OPTION,
    script,
    ...plan.outputArgs,
  ]);
  const px = (t: number): number[] =>
    Array.from(
      execFileSync(FFMPEG, [
        "-v",
        "error",
        "-ss",
        String(t),
        "-i",
        out,
        "-frames:v",
        "1",
        "-vf",
        "crop=4:4:318:178,scale=1:1",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
      ]),
    );
  const [before, mid, after] = [px(1.5), px(2.5), px(3.5)];
  assert.ok(before[0] > 200 && before[2] < 60, `red before: ${before}`);
  assert.ok(mid[0] > 60 && mid[2] > 60, `red and blue mixed at the middle: ${mid}`);
  assert.ok(after[2] > 200 && after[0] < 60, `blue after: ${after}`);
});

/** One shot split in two at 2 s, the second piece cropped to its right half, with a dissolve. */
function splitShot(path: string): Project {
  const p = project(path, path, "dissolve");
  const [a, b] = p.clips;
  return {
    ...p,
    assets: [p.assets[0]],
    clips: [
      a,
      {
        ...b,
        assetId: "A",
        in: 2,
        transform: {
          x: 0.5,
          y: 0.5,
          scale: 1,
          opacity: 1,
          crop: { left: 0.5, top: 0, right: 0, bottom: 0 },
        },
      },
    ],
  };
}

test("the same shot going on in another shape: the dissolve's tail takes the incoming shape", () => {
  const p = withTransitions(splitShot("a.mp4"));
  assert.deepEqual(
    p.clips.map((c) => c.id),
    ["a", "a~cauda", "b"],
  );
  const [head, tail] = p.clips as DerivedClip[];
  // Up to the cut as it was, with no tail and no fade.
  assert.equal(head.duration, 2);
  assert.equal(head.tail, undefined);
  assert.equal(head.fadeOut, undefined);
  assert.equal(head.drawAfter, undefined);
  // The tail: the same frames past the cut, fading on top, in the cropped clip's shape.
  assert.equal(tail.start, 2);
  assert.equal(tail.duration, 1);
  assert.equal(tail.tail, 1);
  assert.equal(tail.in, 2);
  assert.equal(tail.fadeOut, 1);
  assert.ok(tail.drawAfter);
  assert.equal(tail.sourceId, "a");
  assert.deepEqual(tail.transform?.crop, { left: 0.5, top: 0, right: 0, bottom: 0 });
  // Another media, or the same one not going on from where it stopped, keeps one tail.
  assert.equal(withTransitions(project("a.mp4", "b.mp4", "dissolve")).clips.length, 2);
  const jump = splitShot("a.mp4");
  jump.clips[1] = { ...jump.clips[1], in: 3 };
  assert.equal(withTransitions(jump).clips.length, 2);
});

test("export: what the incoming crop hides stays hidden while the same shot dissolves", {
  timeout: 60_000,
}, () => {
  const dir = mkdtempSync(join(tmpdir(), "ediaula-tr-"));
  const a = join(dir, "a.mp4");
  execFileSync(FFMPEG, [
    "-y",
    "-v",
    "error",
    "-f",
    "lavfi",
    "-i",
    "color=c=red:s=640x360:r=30:d=4",
    "-c:v",
    "libx264",
    "-preset",
    "ultrafast",
    "-pix_fmt",
    "yuv420p",
    a,
  ]);
  const out = join(dir, "out.mp4");
  const plan = buildExportPlan(
    { ...splitShot(a), assets: [{ ...video("A", a, 4), hasAudio: false }] },
    {
      outPath: out,
      width: 640,
      height: 360,
      fps: 30,
      videoBitrate: 2000,
      normalizeLoudness: false,
      encoder: "x264",
    },
  );
  const script = join(dir, "f.txt");
  writeFileSync(script, plan.filter);
  execFileSync(FFMPEG, [
    "-y",
    "-v",
    "error",
    ...plan.inputArgs,
    FILTER_SCRIPT_OPTION,
    script,
    ...plan.outputArgs,
  ]);
  const px = (t: number, x: number): number[] =>
    Array.from(
      execFileSync(FFMPEG, [
        "-v",
        "error",
        "-ss",
        String(t),
        "-i",
        out,
        "-frames:v",
        "1",
        "-vf",
        `crop=4:4:${x}:178,scale=1:1`,
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
      ]),
    );
  assert.ok(px(1.5, 158)[0] > 200, `left half red before the cut: ${px(1.5, 158)}`);
  // Halfway through the dissolve the left half, cut away from here on, is already empty.
  assert.ok(px(2.5, 158)[0] < 40, `left half empty during the dissolve: ${px(2.5, 158)}`);
  assert.ok(px(2.5, 478)[0] > 200, `right half red during the dissolve: ${px(2.5, 478)}`);
});
