import assert from "node:assert/strict";
import { test } from "node:test";
import { evaluateTrack } from "@informach/edi-motion";
import { armPose, mouthChanges, mouths, pointAt, viseme } from "@informach/edi-motion/acting";
import { alignment, anchor } from "@informach/edi-speech/phones";
import { executeDocumentTransaction } from "./documentCommands";
import { newProject, parseProject } from "./project";

test("Profiles meet at the sternum for all shoulder widths", () => {
  for (const width of [56, 60, 66, 70, 83, 87]) {
    for (const side of ["d", "e"] as const) {
      const sign = side === "d" ? 1 : -1;
      const x = 240 + width * sign;
      const p = armPose("palma", side, x);
      assert.equal(p.hand, "palma");
      const shoulder = p.shoulder - sign * 10;
      const forearm = shoulder + p.elbow + sign * 5;
      const wrist =
        x - 89 * Math.sin((shoulder * Math.PI) / 180) - 84 * Math.sin((forearm * Math.PI) / 180);
      assert.ok(Math.abs(wrist - 240 - sign * 10) < 0.001);
      const height =
        89 * Math.cos((shoulder * Math.PI) / 180) + 84 * Math.cos((forearm * Math.PI) / 180);
      assert.ok(Math.abs(height - 33) < 0.001);
      assert.ok(Math.abs(forearm + sign * p.palmRotation!) < 0.001);
    }
  }
  assert.equal(armPose("palma", "d").hand, "open");
});

test("PT-BR: MFA flags, closed lips, rests, seek and local correction", () => {
  const { words, phones } = alignment({
    tiers: {
      words: {
        entries: [
          [0, 0.4, "papai"],
          [0.8, 1, "papai"],
        ],
      },
      phones: {
        entries: [
          [0, 0.1, "p_B"],
          [0.1, 0.4, "a_I"],
          [0.4, 0.8, "sil"],
          [0.8, 1, "i_E"],
        ],
      },
    },
  });
  assert.equal(viseme("ɐ̃_I"), "A");
  assert.equal(viseme("f_S"), "FV");
  assert.equal(viseme("w_E"), "U");
  assert.equal(viseme("m_B"), "MBP");
  assert.throws(() => anchor(words, "papai"));
  assert.equal(anchor(words, "papai", 2).start, 0.8);
  assert.deepEqual(
    mouthChanges(phones, 30, 30, [{ from: 9, to: 10, pose: "O" }]).map((k) => k.pose),
    ["MBP", "A", "O", "A", "rest", "I", "rest"],
  );
  assert.equal(pointAt(200, 0, 75, 70, 1).reachable, false);
  assert.equal(pointAt(120, 0, 75, 70, 1).reachable, true);
});
test("v28 continues to open, v29 round-trips manual poses through a transaction", () => {
  const old = { ...newProject(), version: 28 };
  const project = parseProject(old);
  assert.equal(project.version, 29);
  const board = project.artboards[0]!;
  const targets = Object.fromEntries(mouths.map((p) => [p, "node-" + p]));
  const id = "animation-voice";
  project.motion.animations.push({
    id,
    name: "Voz",
    fps: 30,
    frames: 30,
    mode: "once",
    tracks: [],
  });
  const names = [
    ...mouths,
    "Câmera",
    ...["d", "e"].flatMap((s) =>
      ["braco", "antebraco", "point", "present", "alto", "open"].map((n) => "ator-" + n + "-" + s),
    ),
  ];
  const nodes = names.map((p) => ({
    tag: "g",
    id: p === "Câmera" ? "node-camera" : "node-" + p,
    name: p,
    attrs: {},
    ...(p === "Câmera"
      ? {
          transform: {
            px: 960,
            py: 540,
            x: 0,
            y: 0,
            sx: 1,
            sy: 1,
            rotation: 0,
            opacity: 100,
          },
        }
      : {}),
    children: [],
  }));
  const row = { start: 0, end: 1, text: "a" };
  const production = {
    version: 1,
    course: "curso",
    clip: "aula",
    speaker: "ator",
    animationId: id,
    profile: {
      area: "teste",
      band: "um",
      role: "aluno",
      palette: "blue",
      revision: "r1",
      colors: {},
      fonts: [],
    },
    audio: "UklGRg==",
    format: "wav",
    source: "arquivo",
    duration: 1,
    targets,
    words: [row],
    phones: [row],
    overrides: [],
  };
  const raw = {
    ...project,
    artboards: [{ ...board, production, scene: { ...board.scene, nodes } }],
  };
  assert.throws(() => parseProject({ ...raw, version: 28 }));
  const p = parseProject(raw);
  const guest = {
    actor: "aluna",
    targets: Object.fromEntries(mouths.map((m) => [m, "node-guest-" + m])),
    lines: [{ from: 8, to: 15 }],
  };
  const dialogue = parseProject({
    ...raw,
    artboards: [
      {
        ...raw.artboards[0],
        production: { ...production, guests: [guest] },
        scene: {
          ...board.scene,
          nodes: [
            ...nodes,
            ...mouths.map((m) => ({
              id: "node-guest-" + m,
              tag: "g",
              name: "node-guest-" + m,
              attrs: {},
              children: [],
            })),
          ],
        },
      },
    ],
  });
  const dialogId = crypto.randomUUID();
  const adjusted = executeDocumentTransaction(
    { project: dialogue, revision: 0, sessionId: dialogId },
    {
      projectId: dialogue.id,
      sessionId: dialogId,
      revision: 0,
      artboardId: board.id,
      commands: [{ type: "lesson-mouth", pose: "O", from: 9, to: 12 }],
    },
  );
  const guestTracks = adjusted.project.motion.animations[0]!.tracks;
  const opacity = (id: string, f: number) =>
    evaluateTrack(guestTracks.find((t) => t.targetId === id)!, f);
  assert.equal(opacity("node-guest-O", 10), 100);
  assert.equal(opacity("node-rest", 10), 100);
  assert.equal(opacity("node-guest-rest", 15), 100);
  assert.equal(opacity("node-A", 15), 100);
  const sessionId = crypto.randomUUID();
  const result = executeDocumentTransaction(
    { project: p, revision: 0, sessionId },
    {
      projectId: p.id,
      sessionId,
      revision: 0,
      artboardId: board.id,
      commands: [
        { type: "lesson-mouth", pose: "MBP", from: 2, to: 6 },
        { type: "lesson-mouth", pose: "O", from: 3, to: 4 },
      ],
    },
  );
  const saved = parseProject(JSON.parse(JSON.stringify(result.project)));
  assert.deepEqual(
    saved.artboards[0]?.production?.overrides.map((o) => [o.from, o.to, o.pose]),
    [
      [2, 3, "MBP"],
      [3, 4, "O"],
      [4, 6, "MBP"],
    ],
  );
  assert.equal(saved.motion.animations[0]?.tracks.length, 10);
  assert.deepEqual(saved.artboards[0]?.scene, p.artboards[0]?.scene);
  const edit = (commands: unknown[]) =>
    executeDocumentTransaction(
      { project: saved, revision: 0, sessionId },
      {
        projectId: saved.id,
        sessionId,
        revision: 0,
        artboardId: board.id,
        commands,
      },
    );
  const shot = {
    type: "lesson-shot",
    from: 7,
    to: 16,
    zoom: 1.35,
    box: { x: 600, y: 200, width: 740, height: 550 },
  };
  const gesture = {
    type: "lesson-gesture",
    actor: "ator",
    from: 4,
    to: 12,
    pose: "apontar-e",
  };
  const changed = edit([shot, gesture]).project;
  const tracks = changed.motion.animations[0]!.tracks;
  const point = tracks.find((t) => t.targetId === "node-ator-antebraco-e")!;
  const zoom = tracks.find((t) => t.targetId === "node-camera" && t.property === "sx")!;
  assert.deepEqual(
    [3, 4, 11, 12].map((f) => evaluateTrack(point, f)),
    [0, 32, 32, 0],
  );
  assert.deepEqual(
    [6, 7, 15, 16].map((f) => evaluateTrack(zoom, f)),
    [1, 1.35, 1.35, 1],
  );
  assert.deepEqual(changed.artboards[0]?.scene, saved.artboards[0]?.scene);
  assert.throws(() => edit([{ ...gesture, actor: "ausente" }]));
  assert.throws(() => edit([{ ...shot, box: { x: 600, y: 1000, width: 420, height: 78 } }]));
});
