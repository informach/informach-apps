// Limpeza final antes de exportar (regras de edição, 17/11/2026), com o projeto aberto. Estado:
//   projeto   caminho do .ediaula aberto (lido depois de salvar, para saber os ids)
//   edicao    pasta de edição da parte: lê comandos-revisar.json, comandos-pecas.json, acabamento.json e
//             comandos-aplicado.json, e escreve relatorio.md e as fotos em conferir/
// Faz:
//   - apaga os pedaços com menos de 3 quadros (sobras de corte) e fecha os buracos desse tamanho na faixa da
//     gravação;
//   - acaba a aula no último quadro com imagem (zoom, marcação e música não passam dele);
//   - troca o "Quadro estendido" pela gravação estendida quando a gravação continua no trecho;
//   - confere os vínculos .edisvg: o arquivo existe, o render chegou, nenhuma peça ficou achatada (imagem ou
//     vídeo solto com nome de peça);
//   - fotografa cada marcação durante o zoom (get_frame composto), para conferir se cai no bloco certo;
//   - confere marcações sobrepostas, remove as faixas vazias e roda a verificação antes de exportar;
//   - escreve o relatório: peças criadas sem .edisvg e o que precisa de revisão humana.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { basename, join } from "node:path";
import { ferramentas, fimDe, gravacao, lerProjeto } from "./comum.mjs";
import { chamar } from "./ia.mjs";

const PECA = /^(capa|secao|caixa|balao|destaque|conceito|encerramento)(-|\.)/i;

const lerJson = (arq, padrao) => {
  try {
    return JSON.parse(readFileSync(arq, "utf8"));
  } catch {
    return padrao;
  }
};
const tempo = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`;

export default async function revisaoFinal(ctx) {
  const st = ctx.state;
  if (!st.projeto || !st.edicao) throw new Error("faltam projeto e edicao no estado");
  const { ia, revisao } = ferramentas(ctx);
  const ler = () => lerProjeto(ctx, st.projeto);
  const feito = [];
  const revisar = [];

  // 1. Pedaços com menos de 3 quadros.
  let proj = await ler();
  const quadro = 1 / (proj.d.settings.fps || 30);
  const migalhas = proj.d.clips.filter((c) => c.duration < 3 * quadro - 1e-6);
  if (migalhas.length) {
    await ia("remove_clips", { clip_ids: migalhas.map((c) => c.id), revision: await revisao() });
    feito.push(
      `apagados ${migalhas.length} pedaços com menos de 3 quadros: ${migalhas.map((c) => `${proj.nome(c)} em ${tempo(c.start)}`).join("; ")}`,
    );
    // O pedaço apagado deixa um buraco (na faixa da tela, quadros pretos entre a animação e a gravação):
    // o clipe que vem logo depois na mesma faixa volta a começar onde o pedaço começava.
    for (const m of migalhas) {
      const depois = proj.d.clips.find(
        (c) =>
          c.trackId === m.trackId && !migalhas.includes(c) && Math.abs(c.start - fimDe(m)) < 0.02,
      );
      if (!depois) continue;
      // Nunca antes do fim do clipe anterior: um pedaço de 0 s entre dois clipes encostados não deixa buraco,
      // e esticar sobre ele cobriria o anterior (Ilha A3P7, 0:30.6, "buraco de 0.00 s").
      const fimAntes = Math.max(
        0,
        ...proj.d.clips
          .filter(
            (c) => c.trackId === m.trackId && !migalhas.includes(c) && fimDe(c) <= m.start + 0.02,
          )
          .map(fimDe),
      );
      const inicio = Math.round(Math.max(m.start, fimAntes) * 1000) / 1000;
      if (depois.start - inicio < 0.005) continue;
      try {
        await ia("trim_clip", {
          clip_id: depois.id,
          start: inicio,
          revision: await revisao(),
        });
        feito.push(`${tempo(m.start)}: ${proj.nome(depois)} esticado sobre o pedaço apagado`);
      } catch (e) {
        revisar.push(
          `${tempo(m.start)}: buraco de ${m.duration.toFixed(2)} s na faixa de ${proj.nome(depois)} (${e.message})`,
        );
      }
    }
  }

  // 1b. Vãos entre os clipes que cobrem a tela inteira (gravação, animações, capa, vinheta), em qualquer faixa:
  // quadros vazios (branco ou preto) que piscam na emenda de um corte. Ilha A3P7, 0:23.6: a gravação acabava em
  // 23,567 e a animação começava em 23,633; Cadê A1P4, 2:59.5: um vão de 7 ms entre a gravação acelerada e a
  // animação (Helena, 28/11/2026: "fica um espacozinho mínimo ali em branco e aí dá umas piscadas"). Estica o
  // clipe de antes, se a mídia dele continua; senão, o de depois volta a começar no fim do de antes. Roda aqui e
  // de novo no fim, porque os passos seguintes ainda mexem nas pontas dos clipes.
  const POR_CIMA = /HeyGen|Debinha|Ded[ée]/;
  // semTela: a mesma conta só entre as animações, sem a gravação. Quando a gravação passa por baixo (em outra faixa),
  // ela cobre o vão entre duas cenas seguidas e a primeira volta não o vê.
  const fecharVaos = async (semTela = false) => {
    proj = await ler();
    const base = proj.d.clips
      .filter((c) => {
        const m = proj.asset(c);
        const faixa = proj.trilha(c.trackId);
        return (
          m &&
          faixa?.kind === "video" &&
          !faixa.hidden &&
          !c.annotation &&
          !c.zoomLayer &&
          (m.kind === "video" || m.kind === "image") &&
          !POR_CIMA.test(m.name ?? "") &&
          !(semTela && proj.nome(c).startsWith("Tela"))
        );
      })
      .sort((a, b) => a.start - b.start);
    let antes = base[0];
    for (const depois of base.slice(1)) {
      const buraco = depois.start - fimDe(antes);
      // A partir de 0,1 ms, o mesmo limite da verificação (shared/cutawayJoins.ts): o render de 44,033 com a cena
      // seguinte em 44,0333 dava "Vão de um quadro" (Farol A3P6).
      if (buraco > 1e-4 && buraco < 0.3) {
        const midia = proj.asset(antes);
        const sobra = midia?.duration
          ? midia.duration - (antes.in ?? 0) - antes.duration * (antes.speed ?? 1)
          : 0;
        try {
          if (!midia?.link && sobra >= buraco * (antes.speed ?? 1) + 0.001)
            await ia("trim_clip", {
              clip_id: antes.id,
              end: depois.start,
              revision: await revisao(),
            });
          else if (
            !proj.asset(depois)?.link &&
            (depois.in ?? 0) >= buraco * (depois.speed ?? 1) + 0.001
          )
            await ia("trim_clip", {
              clip_id: depois.id,
              start: fimDe(antes),
              revision: await revisao(),
            });
          else if (buraco < 2 * quadro + 0.001)
            // Dois renders vinculados (sem mídia sobrando) com até dois quadros entre eles, arredondamento do
            // comprimento do render (Cadê A2P2: 1 ms; A2P1: 34 ms): o de depois encosta no de antes.
            await ia("move_clips", {
              clip_ids: [depois.id],
              start: fimDe(antes),
              revision: await revisao(),
            });
          else throw new Error("nenhum dos dois clipes tem mídia para cobrir");
          feito.push(
            `${tempo(fimDe(antes))}: vão de ${(buraco * 1000).toFixed(0)} ms fechado entre ${proj.nome(antes)} e ${proj.nome(depois)}`,
          );
        } catch (e) {
          revisar.push(
            `${tempo(fimDe(antes))}: vão de ${(buraco * 1000).toFixed(0)} ms entre ${proj.nome(antes)} e ${proj.nome(depois)} (${e.message ?? e})`,
          );
        }
      }
      if (fimDe(depois) > fimDe(antes)) antes = depois;
    }
  };
  await fecharVaos();
  await fecharVaos(true);

  // 1c. A aula acaba no último quadro com imagem: um zoom, uma marcação ou a música que passam dele deixam tela
  // preta no fim (Ilha A3P3: a gravação acabava em 46,633, e o zoom e a música iam até 46,79).
  proj = await ler();
  const ehVideo = (c) => proj.trilha(c.trackId)?.kind === "video";
  const fimImagem = Math.max(
    0,
    ...proj.d.clips.filter((c) => ehVideo(c) && !c.zoomLayer && !c.annotation).map(fimDe),
  );
  for (const c of proj.d.clips.filter((x) => fimDe(x) > fimImagem + quadro / 2)) {
    const musica = /^Música/.test(proj.trilha(c.trackId)?.name ?? "");
    if (!c.zoomLayer && !c.annotation && !musica) {
      revisar.push(
        `${tempo(fimImagem)}: ${proj.nome(c)} passa ${(fimDe(c) - fimImagem).toFixed(2)} s do último quadro com imagem`,
      );
      continue;
    }
    if (c.start >= fimImagem - quadro)
      await ia("remove_clips", { clip_ids: [c.id], revision: await revisao() });
    else
      await ia("trim_clip", {
        clip_id: c.id,
        end: Math.round(fimImagem * 1000) / 1000,
        revision: await revisao(),
      });
    feito.push(`${proj.nome(c) || "clipe"} acaba com a imagem, em ${tempo(fimImagem)}`);
  }

  // 2. Quadro estendido -> a gravação estendida, quando ela continua no trecho.
  proj = await ler();
  for (const s of proj.d.clips.filter((c) => proj.asset(c)?.generated === "still")) {
    const origem = proj.asset(s).still?.assetId;
    const antes = proj.d.clips.find(
      (c) => c.trackId === s.trackId && c.assetId === origem && Math.abs(fimDe(c) - s.start) < 0.02,
    );
    const midia = antes && proj.d.assets.find((a) => a.id === antes.assetId);
    const precisa = antes ? antes.in + (fimDe(s) - antes.start) * (antes.speed ?? 1) : Infinity;
    if (!midia || precisa > midia.duration - 0.01) {
      revisar.push(
        `${tempo(s.start)}: quadro estendido mantido (${antes ? "a gravação acaba antes" : "não há a gravação logo antes dele"})`,
      );
      continue;
    }
    await ia("remove_clips", { clip_ids: [s.id], revision: await revisao() });
    await ia("trim_clip", {
      clip_id: antes.id,
      end: Math.round(fimDe(s) * 1000) / 1000,
      revision: await revisao(),
    });
    feito.push(`${tempo(s.start)}: quadro estendido trocado pela gravação`);
  }

  // 3. Vínculos .edisvg.
  proj = await ler();
  const usados = new Set(proj.d.clips.map((c) => c.assetId));
  for (const a of proj.d.assets.filter((x) => usados.has(x.id))) {
    if (a.link) {
      if (!existsSync(a.link.project))
        revisar.push(
          `${a.name}: o arquivo ${a.link.project} não existe (o clipe mostra o último render)`,
        );
      else if (!a.link.animationId || !a.link.hash)
        revisar.push(
          `${a.name}: o render do EdiSVG ainda não chegou (abra o condutor do EdiSVG e salve a peça)`,
        );
    } else if (
      (PECA.test(basename(a.path ?? "")) || PECA.test(a.name)) &&
      // A cena com um vídeo de verdade (edicao/cena_video.py) é um MP4 de propósito: o EdiSVG não guarda vídeo.
      !(/^conceito-\d+-/i.test(basename(a.path ?? "")) && /\.mp4$/i.test(a.path ?? ""))
    ) {
      revisar.push(
        `${a.name}: peça sem vínculo (imagem ou vídeo achatado); ponha o .edisvg vinculado no lugar`,
      );
    }
  }

  // 4. Marcações: nunca duas ao mesmo tempo, e a foto de cada uma durante o zoom.
  const marcacoes = proj.d.tracks.find((t) => t.name === "Marcações")?.id;
  const marca = proj.d.clips
    .filter((c) => c.annotation || (c.trackId === marcacoes && proj.asset(c)?.link))
    .filter((c) => !(c.annotation && c.groupId))
    .sort((a, b) => a.start - b.start);
  for (let k = 1; k < marca.length; k++)
    if (marca[k].start < fimDe(marca[k - 1]) - 0.01)
      revisar.push(
        `${tempo(marca[k].start)}: marcações sobrepostas (${proj.nome(marca[k - 1])} e ${proj.nome(marca[k])})`,
      );
  const zooms = proj.d.clips.filter((c) => c.zoomLayer);
  const fotos = [];
  const pasta = join(st.edicao, "conferir");
  mkdirSync(pasta, { recursive: true });
  for (const c of marca) {
    const meio = (c.start + fimDe(c)) / 2;
    if (!zooms.some((z) => z.start <= meio && meio <= fimDe(z))) continue;
    const r = await chamar(ctx, "get_frame", { time: meio, composited: true, max_width: 960 });
    const img = r?.images?.[0];
    const b64 = typeof img === "string" ? img : (img?.data ?? img?.base64);
    if (!b64) continue;
    const arq = join(pasta, `marcacao-${meio.toFixed(1)}.jpg`);
    writeFileSync(arq, Buffer.from(b64.replace(/^data:[^,]+,/, ""), "base64"));
    fotos.push(`${tempo(meio)} ${proj.nome(c)}: ${basename(arq)}`);
  }

  // 5. Faixas vazias (menos a dos cliques: removê-la desliga o som de clique).
  proj = await ler();
  const ocupadas = new Set(proj.d.clips.map((c) => c.trackId));
  for (const t of proj.d.tracks.filter((x) => !ocupadas.has(x.id) && x.name !== "Cliques")) {
    try {
      await ia("remove_track", { track_id: t.id, revision: await revisao() });
      feito.push(`faixa vazia removida: ${t.name}`);
    } catch (err) {
      revisar.push(`faixa vazia ${t.name}: ${String(err.message ?? err)}`);
    }
  }

  // 5b. Os vãos de novo: os passos de cima mexeram nas pontas dos clipes.
  await fecharVaos();
  await fecharVaos(true);

  // 6. Verificação antes de exportar.
  const verif = await chamar(ctx, "check_before_export", { measure_volume: true });
  const pontos = String(verif.text ?? "")
    .split("\n")
    .filter((l) => l.startsWith("- "));
  await ler();

  // 7. Relatório.
  const ed = st.edicao;
  const pecas = lerJson(join(ed, "comandos-pecas.json"), {
    criadas_sem_edisvg: [],
    revisar: [],
    vinculadas: [],
  });
  const montar = lerJson(join(ed, "comandos-revisar.json"), []);
  const acab = lerJson(join(ed, "acabamento.json"), {});
  const aplicado = lerJson(join(ed, "comandos-aplicado.json"), {});
  const lista = (itens) => (itens?.length ? itens.map((x) => `- ${x}`).join("\n") : "- nada");
  const md = `# Relatório da edição automática

Projeto: ${basename(st.projeto)}

## Peças criadas sem .edisvg

${lista(pecas.criadas_sem_edisvg)}

## Peças vinculadas ao EdiSVG

${lista(pecas.vinculadas)}

## Para revisão humana

${lista([
  ...montar,
  ...pecas.revisar,
  ...(aplicado.falhas ?? []).map((f) => `falhou ao aplicar: ${f}`),
  ...(acab.revisar ?? []),
  ...revisar,
])}

## Verificação antes de exportar

${pontos.length ? pontos.join("\n") : "- nada a corrigir"}

## Marcações durante o zoom (conferir se caem no bloco certo)

Fotos em \`conferir/\`:

${lista(fotos)}

## Limpeza feita

${lista(feito)}
`;
  writeFileSync(join(ed, "relatorio.md"), md);
  return { relatorio: join(ed, "relatorio.md"), feito, revisar, verificacao: pontos };
}
