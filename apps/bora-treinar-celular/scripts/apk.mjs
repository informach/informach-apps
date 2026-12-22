// Gera o APK assinado do Bora Treinar no celular: build web, cópia para o projeto Android e
// Gradle. Uso: `pnpm --filter @informach/bora-treinar-celular apk`.
//
// Precisa do JDK 21 e do Android SDK (veja o README). A chave de assinatura fica fora do
// repositório, num .properties com `arquivo`, `apelido` e `senha`; o caminho vem de
// BORA_CELULAR_CHAVE (padrão D:/HELENA/chaves/bora-treinar-celular.properties).
import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const app = join(dirname(fileURLToPath(import.meta.url)), "..");
const windows = process.platform === "win32";

function acharJava() {
  if (process.env.JAVA_HOME) return process.env.JAVA_HOME;
  const base = "C:/Program Files/Microsoft";
  const jdk = existsSync(base) && readdirSync(base).find((d) => d.startsWith("jdk-21"));
  if (jdk) return join(base, jdk);
  throw new Error("JDK 21 não encontrado. Instale com: winget install Microsoft.OpenJDK.21");
}

function acharSdk() {
  const sdk =
    process.env.ANDROID_HOME ??
    process.env.ANDROID_SDK_ROOT ??
    join(process.env.LOCALAPPDATA ?? join(homedir(), "AppData/Local"), "Android/Sdk");
  if (!existsSync(sdk)) throw new Error(`Android SDK não encontrado em ${sdk}.`);
  return sdk;
}

function lerChave() {
  const caminho =
    process.env.BORA_CELULAR_CHAVE ?? "D:/HELENA/chaves/bora-treinar-celular.properties";
  if (!existsSync(caminho)) throw new Error(`Chave de assinatura não encontrada em ${caminho}.`);
  const props = Object.fromEntries(
    readFileSync(caminho, "utf8")
      .split(/\r?\n/)
      .filter((l) => l.includes("=") && !l.startsWith("#"))
      .map((l) => [l.slice(0, l.indexOf("=")).trim(), l.slice(l.indexOf("=") + 1).trim()]),
  );
  for (const k of ["arquivo", "apelido", "senha"])
    if (!props[k]) throw new Error(`Falta "${k}" em ${caminho}.`);
  return props;
}

const chave = lerChave();
// a senha vai ao Gradle pelo ambiente (ORG_GRADLE_PROJECT_*), nunca na linha de comando, que
// aparece em mensagens de erro
const env = {
  ...process.env,
  JAVA_HOME: acharJava(),
  ANDROID_HOME: acharSdk(),
  "ORG_GRADLE_PROJECT_android.injected.signing.store.file": chave.arquivo,
  "ORG_GRADLE_PROJECT_android.injected.signing.store.password": chave.senha,
  "ORG_GRADLE_PROJECT_android.injected.signing.key.alias": chave.apelido,
  "ORG_GRADLE_PROJECT_android.injected.signing.key.password": chave.senha,
};
function rodar(cmd, args, cwd = app) {
  try {
    execFileSync(cmd, args, { cwd, env, stdio: "inherit", shell: windows });
  } catch {
    console.error(`\nFalhou: ${cmd} ${args[0] ?? ""}. A saída acima diz o motivo.`);
    process.exit(1);
  }
}

const versao = JSON.parse(readFileSync(join(app, "package.json"), "utf8")).version;
// versionCode cresce com a versão: 0.1.0 → 100, 1.2.3 → 10203
const [maior, menor, patch] = versao.split(".").map(Number);
const versionCode = maior * 10000 + menor * 100 + patch;

rodar("pnpm", ["build"]);
rodar("pnpm", ["exec", "cap", "sync", "android"]);
const android = join(app, "android");
rodar(
  join(android, windows ? "gradlew.bat" : "gradlew"),
  ["assembleRelease", "--no-daemon", `-PversaoNome=${versao}`, `-PversaoCodigo=${versionCode}`],
  android,
);

const gerado = join(app, "android/app/build/outputs/apk/release/app-release.apk");
const destino = join(app, "release", `bora-treinar-${versao}.apk`);
mkdirSync(dirname(destino), { recursive: true });
copyFileSync(gerado, destino);
console.log(`\nAPK pronto: ${destino}`);
