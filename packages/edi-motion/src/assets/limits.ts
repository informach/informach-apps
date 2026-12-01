export const ASSET_BYTES = 4_000_000;
/** All of a project's assets together (12 MB: about 16 MB of base64 in the project file). */
export const CATALOG_BYTES = 12_000_000;
export const ASSET_BASE64_CHARS = Math.ceil(ASSET_BYTES / 3) * 4;
export const IMAGE_PIXELS = 16_000_000;
/** All of the catalog's images together; one image still stops at IMAGE_PIXELS. */
export const CATALOG_PIXELS = 48_000_000;
export const FONT_TABLE_BYTES = 16_000_000;
export const AUDIO_SECONDS = 30;
export function assertAssetBytes(bytes: Uint8Array) {
  if (!(bytes instanceof Uint8Array) || bytes.byteLength < 1 || bytes.byteLength > ASSET_BYTES)
    throw new Error("Recurso vazio ou maior que 4 MB.");
}
