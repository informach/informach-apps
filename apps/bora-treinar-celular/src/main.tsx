import "@fontsource-variable/inter";
import "@fontsource-variable/plus-jakarta-sans";
import "@/app/globals.css";
import "@/app/bora.css";
import "./celular.css";
import { instalarApisNativas } from "./nativo/fala";
import { noAparelho } from "./nativo/plataforma";
import { instalarBotaoVoltar } from "./nativo/voltar";

// antes de qualquer módulo do treino: a voz e a tela acesa leem as APIs ao carregar
instalarApisNativas();

async function iniciar() {
  const [{ abrirBanco }, { createRoot }, { App }] = await Promise.all([
    import("./banco/banco"),
    import("react-dom/client"),
    import("./app"),
  ]);
  const motor = noAparelho()
    ? await (await import("./banco/nativo")).motorNativo()
    : await (await import("./banco/navegador")).motorDoNavegador();
  await abrirBanco(motor);
  await sincronizarAoAbrir();
  const raiz = document.getElementById("app");
  if (!raiz) throw new Error("Sem o elemento #app.");
  createRoot(raiz).render(<App />);
  instalarBotaoVoltar();
}

/** O fuso do aparelho na primeira abertura, e os lembretes remarcados (o Android pode perdê-los). */
async function sincronizarAoAbrir() {
  const [{ getFamily, setTimezone }, { agendarLembretes }, { fusoValido, FUSO_PADRAO }] =
    await Promise.all([
      import("./substitutos/features/familia/repository"),
      import("./nativo/lembretes"),
      import("@/lib/datas"),
    ]);
  const familia = await getFamily();
  const fuso = Intl.DateTimeFormat().resolvedOptions().timeZone;
  if (familia?.timezone === FUSO_PADRAO && fuso !== FUSO_PADRAO && fusoValido(fuso))
    await setTimezone("aparelho", fuso);
  if (familia?.reminderDays)
    await agendarLembretes(familia.reminderDays, familia.reminderHour).catch(() => undefined);
}

iniciar().catch((erro: unknown) => {
  console.error(erro);
  document.body.innerHTML = `<main class="profiles"><h1>O app não abriu</h1><p class="muted">${
    erro instanceof Error ? erro.message : String(erro)
  }</p></main>`;
});
