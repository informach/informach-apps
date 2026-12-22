import { existsSync, readdirSync, rmSync } from "node:fs";
import path from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";

const raiz = import.meta.dirname;
const web = path.resolve(raiz, "../bora-treinar/src");
const substitutos = path.resolve(raiz, "src/substitutos");
const extensoes = [".ts", ".tsx"];

/**
 * O app do celular reaproveita o código do Bora Treinar web. Os módulos que falam com o servidor
 * (repositórios, server actions, planos) têm uma versão local em `src/substitutos`, no mesmo
 * caminho relativo: quando o código web importa um deles, o build usa o substituto. Vale tanto
 * para `@/features/...` quanto para `./repository`.
 */
function substituirModulosDoServidor(): Plugin {
  return {
    name: "bora-celular:substitutos",
    enforce: "pre",
    async resolveId(source, importer, options) {
      if (!importer || source.startsWith("\0")) return null;
      const resolvido = await this.resolve(source, importer, { ...options, skipSelf: true });
      if (!resolvido || resolvido.external) return resolvido;
      const arquivo = resolvido.id.split("?")[0] ?? resolvido.id;
      const relativo = path.relative(web, arquivo);
      if (relativo.startsWith("..") || path.isAbsolute(relativo)) return resolvido;
      const semExtensao = relativo.replace(/\.(ts|tsx)$/, "");
      for (const ext of extensoes) {
        const candidato = path.join(substitutos, semExtensao + ext);
        if (existsSync(candidato)) return candidato;
      }
      return resolvido;
    },
  };
}

/**
 * A pasta pública é a do app web; no APK sobram arquivos que o celular nunca usa: o service worker,
 * o manifest e as duas variantes do WASM do MediaPipe para navegador sem SIMD e para worker de
 * módulo (a WebView do Android tem SIMD). São uns 27 MB a menos no APK.
 */
function enxugarPastaPublica(): Plugin {
  return {
    name: "bora-celular:enxugar",
    apply: "build",
    closeBundle() {
      const dist = path.resolve(raiz, "dist");
      for (const f of ["sw.js", "manifest.webmanifest"])
        rmSync(path.join(dist, f), { force: true });
      const wasm = path.join(dist, "mediapipe/wasm");
      if (!existsSync(wasm)) return;
      for (const versao of readdirSync(wasm))
        for (const f of readdirSync(path.join(wasm, versao)))
          if (/^vision_wasm_(module|nosimd)_internal\./.test(f))
            rmSync(path.join(wasm, versao, f), { force: true });
    },
  };
}

export const aliases = {
  "@/": `${web}/`,
  "~/": `${path.resolve(raiz, "src")}/`,
  "server-only": path.resolve(raiz, "src/shims/vazio.ts"),
  "next/link": path.resolve(raiz, "src/shims/next-link.tsx"),
  "next/navigation": path.resolve(raiz, "src/shims/next-navigation.ts"),
  "next/dynamic": path.resolve(raiz, "src/shims/next-dynamic.tsx"),
};

export const plugins = [substituirModulosDoServidor()];

export default defineConfig({
  plugins: [...plugins, react(), enxugarPastaPublica()],
  resolve: { alias: aliases },
  // o modelo e o WASM do MediaPipe, o ícone: os mesmos arquivos do app web
  publicDir: path.resolve(raiz, "../bora-treinar/public"),
  server: { fs: { allow: [path.resolve(raiz, "../..")] } },
  build: { target: "es2022", chunkSizeWarningLimit: 4000, sourcemap: false },
  define: { "process.env.NODE_ENV": JSON.stringify(process.env.NODE_ENV ?? "production") },
});
