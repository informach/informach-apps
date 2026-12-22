import { gestures, mouthChanges, mouths } from "@informach/edi-motion/acting";
import type { Production } from "../../../shared/production";
import { narration, setNarration } from "./narration";

export async function loadVoice(p: Production, live: () => boolean) {
  const raw = atob(p.audio);
  return setNarration(
    {
      clipId: p.animationId,
      name: p.clip,
      lines: p.words,
      duration: p.duration,
      lessonStart: 0,
      bytes: Uint8Array.from(raw, (c) => c.charCodeAt(0)),
      mime: p.format === "mp3" ? "audio/mpeg" : "audio/wav",
    },
    live,
  );
}
export function mountActing(
  p: Production | undefined,
  fps: number,
  frame: () => number,
  apply: (c: unknown[]) => void,
) {
  const bar = document.querySelector<HTMLElement>(".narration-bar");
  const label = bar?.querySelector<HTMLElement>(".narration-label");
  if (!bar || !label || !p) return;
  label.textContent = "Boquinhas";
  label.title = "Editar a articulação neste quadro";
  label.tabIndex = 0;
  label.style.cursor = "pointer";
  label.setAttribute("role", "button");
  label.onkeydown = (e) => {
    if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      e.stopPropagation();
      label.click();
    }
  };
  label.onclick = () => {
    const start = Math.min(Math.round(frame()), Math.round(p.duration * fps) - 1);
    const dlg = document.createElement("dialog");
    dlg.style.cssText =
      "background:#172339;color:white;padding:24px;border:1px solid #405571;border-radius:18px;max-width:470px";
    const keys = mouthChanges(p.phones, fps, Math.round(p.duration * fps), p.overrides);
    const now = keys.filter((k) => k.frame <= start).at(-1)?.pose;
    const end = keys.find((k) => k.frame > start)?.frame ?? Math.round(p.duration * fps);
    const heading = document.createElement("h3");
    const active =
      p.guests?.find((g) => g.lines.some((v) => v.from <= start && start < v.to))?.actor ??
      p.speaker;
    heading.textContent = active + " · " + p.profile.band + " · quadro " + start + " · " + now;
    dlg.append(heading);
    const player = document.createElement("audio");
    const voice = narration(p.animationId);
    if (!voice) return;
    player.src = voice.url;
    player.controls = true;
    player.onloadedmetadata = () => {
      player.currentTime = Math.max(0, start / fps - 0.5);
      player.playbackRate = 0.6;
    };
    player.ontimeupdate = () => {
      if (player.currentTime > end / fps + 0.5) player.pause();
    };
    dlg.append(player);
    const duration = document.createElement("input");
    duration.type = "number";
    duration.min = "1";
    duration.max = String(Math.round(p.duration * fps) - start);
    duration.value = String(end - start);
    const range = document.createElement("p");
    range.append("Duração em quadros ", duration);
    dlg.append(range);
    for (const pose of [...mouths, "Automático", "Fechar"]) {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = pose;
      b.style.cssText =
        "padding:9px;margin:4px;border-radius:8px;background:" +
        (now === pose ? "#2362ec" : "#344565") +
        ";color:white";
      b.onclick = () => {
        if (pose !== "Fechar") {
          if (!duration.reportValidity() || !duration.value) return;
          apply([
            {
              type: "lesson-mouth",
              from: start,
              to: start + duration.valueAsNumber,
              pose: pose === "Automático" ? "rest" : pose,
              reset: pose === "Automático",
            },
          ]);
        }
        dlg.close();
      };
      dlg.append(b);
    }
    const actor = document.createElement("input");
    actor.value = active;
    actor.setAttribute("aria-label", "Personagem");
    const select = document.createElement("select");
    for (const g of gestures) select.add(new Option(g, g));
    const applyGesture = document.createElement("button");
    applyGesture.textContent = "Aplicar gesto";
    const notice = document.createElement("p");
    const action = (command: object) => {
      if (!duration.reportValidity() || !duration.value) return;
      try {
        apply([{ from: start, to: start + duration.valueAsNumber, ...command }]);
        dlg.close();
      } catch (error) {
        notice.textContent = String(error);
      }
    };
    applyGesture.onclick = () =>
      action({ type: "lesson-gesture", actor: actor.value, pose: select.value });
    const section = document.createElement("details");
    const title = document.createElement("summary");
    title.textContent = "Gesto e enquadramento no mesmo intervalo";
    section.append(title, actor, select, applyGesture);
    const camera = document.createElement("p");
    const controls = [
      ["X", 560],
      ["Y", 160],
      ["Largura", 960],
      ["Altura", 640],
      ["Zoom", 1.3],
    ] as const;
    const fields = controls.map(([label, v]) => {
      const field = document.createElement("input");
      field.type = "number";
      field.value = String(v);
      field.step = "any";
      field.style.width = "66px";
      field.setAttribute("aria-label", label);
      camera.append(label + " ", field, " ");
      return field;
    });
    const shoot = document.createElement("button");
    shoot.textContent = "Enquadrar alvo";
    shoot.onclick = () => {
      const [x, y, width, height, zoom] = fields.map((f) => f.valueAsNumber);
      action({ type: "lesson-shot", box: { x, y, width, height }, zoom });
    };
    section.append(camera, shoot, notice);
    dlg.append(section);
    dlg.onclose = () => {
      player.pause();
      dlg.remove();
    };
    document.body.append(dlg);
    dlg.showModal();
  };
}
