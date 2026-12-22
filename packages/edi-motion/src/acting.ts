/** All times in seconds until the final sampling step. */
export const mouths = ["rest", "MBP", "A", "E", "I", "O", "U", "FV", "L", "SZ"] as const;
export type Mouth = (typeof mouths)[number];
type Sound = { start: number; end: number; text: string };
export type Override = { from: number; to: number; pose: Mouth };
export function viseme(phone: string): Mouth | null {
  const c = phone
    .replace(/_[BIES]$/, "")
    .normalize("NFD")
    .replace(/[\u0300-\u036fˈˌː]/g, "")
    .toLowerCase();
  if (/^(sil|sp|spn|<eps>|)$/.test(c)) return "rest";
  for (const [chars, pose] of [
    ["mbp", "MBP"],
    ["aɐɑ", "A"],
    ["eɛə", "E"],
    ["ijɪ", "I"],
    ["oɔ", "O"],
    ["uwʊ", "U"],
    ["fv", "FV"],
    ["lʎ", "L"],
    ["szʃʒ", "SZ"],
  ] as const)
    if (chars.includes(c) || (pose === "SZ" && ["dʒ", "tʃ"].includes(c))) return pose;
  return null;
}
export function mouthChanges(phones: Sound[], fps: number, frames: number, edits: Override[] = []) {
  const keys: { frame: number; pose: Mouth }[] = [];
  let automatic: Mouth = "rest";
  let index = 0;
  for (let frame = 0; frame <= frames; frame++) {
    const t = frame / fps;
    while (index < phones.length && phones[index]!.end <= t) index++;
    const p = phones[index],
      next = phones[index + 1];
    const prev = keys.at(-1)?.pose ?? "rest";
    let pose: Mouth = "rest";
    if (p && t >= p.start) {
      const following = next && next.start - p.end < 0.045 ? viseme(next.text) : null;
      const current = viseme(p.text);
      pose = current ?? following ?? (automatic === "MBP" ? "rest" : automatic);
      if (
        current !== "MBP" &&
        current !== "rest" &&
        following &&
        (following === "U" || following === "O" || following === "MBP") &&
        p.end - t < 0.024
      )
        pose = following;
    }
    automatic = pose;
    const override = edits.find((e) => frame >= e.from && frame < e.to);
    if (override) pose = override.pose;
    if (!frame || pose !== prev) keys.push({ frame, pose });
  }
  return keys;
}
export function poseTracks(
  targets: Record<Mouth, string>,
  changes: ReturnType<typeof mouthChanges>,
) {
  return mouths.map((pose, i) => {
    const id = "track-lips-" + targets[pose];
    let last = -1;
    return {
      id,
      targetId: targets[pose],
      property: "opacity" as const,
      keys: changes.flatMap((event, k) => {
        const value = event.pose === pose ? 100 : 0;
        if (value === last) return [];
        last = value;
        return [
          {
            id: "key-lips-" + i + "-" + k,
            frame: event.frame,
            value,
            easing: "hold" as const,
          },
        ];
      }),
    };
  });
}
export const gestures = [
  "repouso",
  "apresentar",
  "apontar-d",
  "apontar-e",
  "palma",
  "maos-ao-alto",
  "aceno",
  "escuta",
] as const;
export type Gesture = (typeof gestures)[number];
/** Angles relative to the arm's authored bind pose. Never mirror the drawing. */
export function armPose(pose: Gesture, side: "d" | "e", shoulderX?: number, actor = "") {
  const sign = side === "d" ? 1 : -1;
  if (pose === "palma" && shoulderX !== undefined) {
    // The two inside edges lie 10 units from their wrists after scaling.
    // Keep both wrists level so both profiles touch at x=240.
    const { shoulder, elbow } = pointAt(240 + sign * 10 - shoulderX, 33, 89, 84, sign);
    return {
      shoulder: shoulder + 10 * sign,
      elbow: elbow - 5 * sign,
      hand: "palma",
      palmRotation: -(shoulder + elbow) * sign,
    };
  }
  // Projects without the profile artwork retain their original pose.
  if (pose === "palma") return { shoulder: 0, elbow: sign * 149, hand: "open" };
  if (pose === "maos-ao-alto") {
    // Leave room for the hair silhouette. Redistribute the bend at the elbow
    // without changing wrist orientation, bone length or hand artwork.
    const angle = raisedShoulder(actor);
    return {
      shoulder: -angle * sign,
      elbow: (angle - 161) * sign,
      hand: "alto",
    };
  }
  if (pose === "apontar-" + side) return { shoulder: -61 * sign, elbow: -32 * sign, hand: "point" };
  if (side === "d" && pose === "aceno") return { shoulder: -49, elbow: -111, hand: "alto" };
  if (side === "d" && pose === "apresentar") return { shoulder: -25, elbow: -69, hand: "alto" };
  return { shoulder: 0, elbow: 0, hand: "open" };
}
export function raisedShoulder(actor: string): number {
  switch (actor) {
    case "debinha-crianca":
      return 96;
    case "debinha-inventor":
      return 104;
    case "debinha-arquiteto":
      return 111;
    case "debinha-visionario":
      return 117;
    case "debora":
      return 120;
    case "vivi":
      return 119;
    case "helena":
      return 126;
    default:
      return 139;
  }
}

// World angles, starting at rest. Bend first so fingertips do not sweep
// beyond the edge of the lesson frame while the elbow is still rising.
export function liftPath(actor: string): [number, number][] {
  if (actor.startsWith("debinha-") || actor === "debora" || actor === "vivi")
    return [
      [10, 5],
      [13, 28],
      [17, 65],
      [21, 110],
      [38, 147],
      [60, 160],
      [83, 165],
    ];
  return [
    [10, 5],
    [4, 28],
    [-10, 69],
    [-14, 111],
    [9, 150],
    [45, 174],
    [86, 180],
  ];
}

/** Camera pivot at the artboard centre. Keep the target inside the inner rectangle. */
export function focusBox(
  box: { x: number; y: number; width: number; height: number },
  zoom: number,
  width = 1920,
  height = 1080,
) {
  const { x, y, width: w, height: h } = box;
  if (
    ![x, y, w, h, zoom, width, height].every(Number.isFinite) ||
    w <= 0 ||
    h <= 0 ||
    x < 0 ||
    y < 0 ||
    x + w > width ||
    y + h > height ||
    zoom < 1
  )
    throw Error("Alvo fora da prancheta.");
  const scale = Math.max(1, Math.min(zoom, (width * 0.9) / w, (height * 0.78) / h));
  const axis = (size: number, center: number) => {
    const limit = ((scale - 1) * size) / 2;
    return Math.max(-limit, Math.min(limit, (size / 2 - center) * scale));
  };
  const tx = axis(width, x + w / 2),
    ty = axis(height, y + h / 2);
  const bottom = height / 2 + (y + h - height / 2) * scale + ty;
  return { scale, x: tx, y: ty, captionOverlap: bottom > height * 0.88 };
}
/** Two-link arm in screen coordinates, relative to an arm hanging straight down. */
export function pointAt(dx: number, dy: number, upper: number, lower: number, side: 1 | -1) {
  const d = Math.hypot(dx, dy),
    r = Math.min(upper + lower, Math.max(Math.abs(upper - lower) + 0.001, d));
  const elbow =
    side *
    Math.acos(
      Math.max(-1, Math.min(1, (r * r - upper * upper - lower * lower) / (2 * upper * lower))),
    );
  const shoulder =
    Math.atan2(-dx, dy) - Math.atan2(lower * Math.sin(elbow), upper + lower * Math.cos(elbow));
  return {
    shoulder: (shoulder * 180) / Math.PI,
    elbow: (elbow * 180) / Math.PI,
    reachable: Math.abs(d - r) < 0.01,
  };
}
