import { Directory, Encoding, Filesystem } from "@capacitor/filesystem";
import { Share } from "@capacitor/share";
import { noAparelho } from "./plataforma";

/** Entrega um arquivo de texto: no celular, pela folha de compartilhar; no navegador, baixando. */
export async function entregarArquivo(nome: string, conteudo: string, titulo: string) {
  if (!noAparelho()) {
    const url = URL.createObjectURL(new Blob([conteudo], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = nome;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 10_000);
    return;
  }
  const { uri } = await Filesystem.writeFile({
    path: nome,
    data: conteudo,
    directory: Directory.Cache,
    encoding: Encoding.UTF8,
  });
  await Share.share({ title: titulo, files: [uri], dialogTitle: titulo });
}
