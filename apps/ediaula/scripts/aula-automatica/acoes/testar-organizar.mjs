// Teste do "organizar blocos" no palco (Moedas A1P4, 29/11/2026): abre a parte numa janela fora da tela, na sessão
// do gravador guiado, expande o Estúdio, espera e chama a ponte; tira prints antes e depois.
// Estado: aula (endereço da aula no palco), parte, saida (pasta dos prints), espera (ms depois de expandir).
import { writeFileSync } from "node:fs";

export default async function testarOrganizar(ctx) {
  const url = `${ctx.state.aula}?parte=${ctx.state.parte ?? 1}`;
  const saida = ctx.state.saida;
  const espera = ctx.state.espera ?? 8000;
  const r = await ctx.app.evaluate(
    async ({ BrowserWindow }, { url, espera }) => {
      const w = new BrowserWindow({
        show: false,
        width: 1920,
        height: 1080,
        webPreferences: { partition: "persist:ediaula-guided-web", offscreen: true },
      });
      const wait = (ms) => new Promise((res) => setTimeout(res, ms));
      const js = (code) => w.webContents.executeJavaScript(code).catch((e) => `erro: ${e}`);
      const foto = async () => (await w.webContents.capturePage()).toPNG().toString("base64");
      const log = [];
      await w.loadURL(url);
      for (let i = 0; i < 40; i++) {
        const s = await js(
          "({ ponte: !!window.__gravacao, ocupado: window.__gravacao?.ocupado?.() ?? null })",
        );
        if (s.ponte && s.ocupado === false) break;
        await wait(500);
      }
      log.push(["pronto", await js("({ ocupado: window.__gravacao?.ocupado?.() })")]);
      const fotos = { antes: await foto() };
      let clicou = "sem botão";
      for (let i = 0; i < 60 && clicou !== "ok"; i++) {
        clicou = await js(
          `(() => { const b = [...document.querySelectorAll("button")].find(x => /Expandir/.test(x.innerText)); if (!b) return "sem botão"; b.click(); return "ok"; })()`,
        );
        if (clicou !== "ok") await wait(500);
      }
      log.push(["expandir", clicou]);
      await wait(espera);
      fotos.expandido = await foto();
      log.push([
        "agir",
        await js(
          `window.__gravacao.agir("organizar blocos").then(r => JSON.stringify(r)).catch(e => "erro: " + e.message)`,
        ),
      ]);
      await wait(1500);
      fotos.depois = await foto();
      w.destroy();
      return { log, fotos };
    },
    { url, espera },
  );
  for (const [k, b64] of Object.entries(r.fotos))
    writeFileSync(`${saida}/organizar-${k}.png`, Buffer.from(b64, "base64"));
  return r.log;
}
