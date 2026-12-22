import { KeepAwake } from "@capacitor-community/keep-awake";
import { TextToSpeech } from "@capacitor-community/text-to-speech";
import { noAparelho } from "./plataforma";

/**
 * A WebView do Android não fala (`speechSynthesis` não existe ou fica mudo) e não segura a tela
 * acesa (`navigator.wakeLock`). O código do treino usa essas duas APIs do navegador; aqui elas
 * ganham uma versão por cima dos plugins nativos, antes de qualquer módulo do treino carregar.
 */
export function instalarApisNativas() {
  if (!noAparelho()) return;
  instalarFala();
  instalarTelaAcesa();
}

class Fala {
  lang = "pt-BR";
  rate = 1;
  pitch = 1;
  volume = 1;
  voice: SpeechSynthesisVoice | null = null;
  onstart: (() => void) | null = null;
  onend: (() => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(public text = "") {}
}

function instalarFala() {
  let fila: Fala[] = [];
  let atual: Fala | null = null;

  const proxima = () => {
    const fala = fila.shift();
    atual = fala ?? null;
    if (!fala) return;
    fala.onstart?.();
    TextToSpeech.speak({
      text: fala.text,
      lang: "pt-BR",
      rate: fala.rate,
      pitch: fala.pitch,
      volume: fala.volume,
      category: "playback",
    })
      .then(
        () => fala.onend?.(),
        () => fala.onerror?.(),
      )
      .finally(() => {
        if (atual === fala) proxima();
      });
  };

  const sintese = {
    speaking: false,
    pending: false,
    paused: false,
    getVoices: () => [] as SpeechSynthesisVoice[],
    addEventListener: () => undefined,
    removeEventListener: () => undefined,
    speak(fala: Fala) {
      // a fala muda que destrava o áudio no iPhone não precisa sair aqui
      if (!fala.text.trim() || fala.volume === 0) return;
      fila.push(fala);
      if (!atual) proxima();
    },
    cancel() {
      const interrompida = atual;
      fila = [];
      atual = null;
      void TextToSpeech.stop().catch(() => undefined);
      interrompida?.onend?.();
    },
    pause: () => undefined,
    resume: () => undefined,
  };
  Object.defineProperty(window, "speechSynthesis", { value: sintese, configurable: true });
  Object.defineProperty(window, "SpeechSynthesisUtterance", { value: Fala, configurable: true });
}

function instalarTelaAcesa() {
  // O player pede um bloqueio novo ao voltar para o app e só então solta o antigo: a tela só pode
  // apagar quando não sobrar nenhum bloqueio ativo.
  let ativos = 0;
  const wakeLock = {
    async request() {
      ativos += 1;
      await KeepAwake.keepAwake();
      let solta = false;
      return {
        type: "screen",
        get released() {
          return solta;
        },
        onrelease: null,
        async release() {
          if (solta) return;
          solta = true;
          ativos = Math.max(0, ativos - 1);
          if (ativos === 0) await KeepAwake.allowSleep();
        },
        addEventListener: () => undefined,
        removeEventListener: () => undefined,
      };
    },
  };
  Object.defineProperty(navigator, "wakeLock", { value: wakeLock, configurable: true });
}
