import { App } from "@capacitor/app";
import { noAparelho } from "./plataforma";

/**
 * O botão Voltar do Android faz o mesmo que o Voltar do controle da TV no app web: no treino,
 * pergunta antes de sair; com um diálogo aberto, fecha o diálogo; nas outras telas, volta uma.
 * Em "Quem vai treinar?" (a porta) ou no Início sem nada antes, sai do app.
 */
export function instalarBotaoVoltar() {
  if (!noAparelho()) return;
  void App.addListener("backButton", ({ canGoBack }) => {
    const caminho = window.location.pathname;
    const naPorta = caminho === "/perfis" || caminho === "/";
    const aberto = document.querySelector("dialog[open]");
    if (!aberto && (naPorta || (caminho === "/inicio" && !canGoBack))) {
      void App.exitApp();
      return;
    }
    // o Backspace é uma das teclas de voltar que o player e a navegação por foco já tratam
    const alvo =
      document.activeElement instanceof HTMLElement ? document.activeElement : document.body;
    const campo = ["INPUT", "TEXTAREA", "SELECT"].includes(alvo.tagName);
    (campo ? document.body : alvo).dispatchEvent(
      new KeyboardEvent("keydown", { key: "Backspace", bubbles: true, cancelable: true }),
    );
  });
}
