/** Intervals exported by MFA in seconds. Preserve original spelling for captions. */
export type Interval = { start: number; end: number; text: string };
export function alignment(json: unknown) {
  const raw = (json as { tiers?: Record<string, { entries?: unknown[] }> })?.tiers;
  function read(kind: string) {
    const keys = Object.keys(raw ?? {}).filter((k) => k.toLowerCase().split(" ").at(-1) === kind);
    if (keys.length !== 1) throw Error("Alinhamento requer um falante por arquivo: " + kind);
    const rows = raw?.[keys[0]!]?.entries;
    if (!Array.isArray(rows) || !rows.length) throw Error("Sem intervalos de " + kind);
    let last = 0;
    return rows
      .map((row) => {
        if (!Array.isArray(row) || row.length !== 3) throw Error("Intervalo inválido");
        const [start, end, text] = row;
        if (
          !Number.isFinite(start) ||
          !Number.isFinite(end) ||
          start < last - 0.001 ||
          end <= start ||
          typeof text !== "string"
        )
          throw Error("Intervalos inválidos em " + kind);
        last = end;
        return { start: Number(start), end: Number(end), text: String(text).trim() };
      })
      .filter((w) => w.text && !/^(sil|sp|<eps>)$/i.test(w.text));
  }
  return { words: read("words"), phones: read("phones") };
}
export function spoken(text: string) {
  return (
    text
      .replace(/\[[^\]]+\]/gu, " ")
      .normalize("NFC")
      .toLocaleLowerCase("pt-BR")
      .match(/[\p{L}\p{N}]+/gu) ?? []
  );
}
export function anchor(words: Interval[], quote: string, occurrence?: number) {
  const tokens = spoken(quote);
  const sequence = words.flatMap((w) => spoken(w.text).map((token) => ({ token, ...w })));
  const matches = sequence.flatMap((_, i) =>
    tokens.length && tokens.every((t, j) => t === sequence[i + j]?.token) ? [i] : [],
  );
  const index = matches[(occurrence ?? 1) - 1];
  if (index === undefined || (!occurrence && matches.length !== 1))
    throw Error("Âncora ausente ou ambígua: " + quote);
  return { start: sequence[index]!.start, end: sequence[index + tokens.length - 1]!.end };
}
