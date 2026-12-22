import { execFile } from "node:child_process";
import { mkdtemp, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { promisify } from "node:util";
import { z } from "zod";
import { RASTER_LIMITS } from "../shared/raster/limits";

const voiceSchema = z.strictObject({
  format: z.enum(["mp3", "wav"]),
  audio: z
    .string()
    .min(4)
    .max(12000000)
    .regex(/^[a-zA-Z0-9+/]+={0,2}$/),
});
/** Accept only the bytes of the captured take. Paths and codec flags are local. */
export async function muxVoice(binary: string, video: Uint8Array, input: unknown) {
  const { audio, format } = voiceSchema.parse(input);
  const dir = await mkdtemp(join(tmpdir(), "edisvg-voz-"));
  try {
    await Promise.all([
      writeFile(join(dir, "imagem.mp4"), video),
      writeFile(join(dir, "voz"), Buffer.from(audio, "base64")),
    ]);
    const out = join(dir, "aula.mp4");
    await promisify(execFile)(
      binary,
      [
        "-v",
        "error",
        "-nostdin",
        "-protocol_whitelist",
        "file",
        "-f",
        "mov",
        "-i",
        "imagem.mp4",
        "-protocol_whitelist",
        "file",
        "-f",
        format,
        "-i",
        "voz",
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "160k",
        "-af",
        "apad",
        "-shortest",
        "-movflags",
        "+faststart",
        out,
      ],
      { cwd: dir, windowsHide: true, timeout: 180000 },
    );
    if ((await stat(out)).size > RASTER_LIMITS.maxBytes.mp4)
      throw Error("O vídeo com narração excede o tamanho permitido.");
    return await readFile(out);
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}
