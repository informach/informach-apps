"""A abertura da parte no kit aprovado (REGRAS.md, seção 10; canvas do kit, frame 7): a capa do curso no fundo, com um
zoom bem lento, o título da parte num cartão verde com o selo "Aula N · Parte N" e a palavra principal no
marca-texto amarelo, e o personagem da capa chamando a criança num balão curto. Sai como pecas/capa-abertura.edisvg,
que o pecas.py põe no lugar do template de abertura do EdiAula.

Uso: capa_kit.py <base.edisvg> <pasta dos blocos> <pasta das peças> --arte capa-cade --aula 1 --parte 4
     --titulo "Faça alguém aparecer" --fala "Bora fazer alguém aparecer?" [--ponta 846,378] [--duracao 3]
--ponta: onde a ponta do balão cai (a cabeça do personagem na capa, em pixels da cena de 1920 x 1080).

O balão só aponta para a capa quando a arte do curso tem o Zappy desenhado (CAPAS_COM_ZAPPY, hoje só a do Cadê). Nas
outras, o Zappy de verdade (zappy_kit, falando) entra ao lado do balão: um balão apontando para o vazio não serve
(Helena, 28/11/2026). --zappy x,y,altura muda o lugar dele.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edisvg_cena import AMARELO, BRANCO, TINTA, VAIVEM, Cena, nid, tf  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402
from kit_cena import (  # noqa: E402
    AMARELO_DEGRAU,
    ENTRELINHA_MARCA,
    balao_fala,
    caixa_marca,
    encaixar_texto,
    largura_card,
    linha_de_base,
    margem_card,
    marca_texto,
    medir,
)

ap = argparse.ArgumentParser()
ap.add_argument("base")
ap.add_argument("blocos")
ap.add_argument("saida")
ap.add_argument("--arte", required=True)
ap.add_argument("--aula", required=True)
ap.add_argument("--parte", required=True)
ap.add_argument("--titulo", required=True)
ap.add_argument("--fala", required=True)
ap.add_argument("--ponta", default="846,378")
ap.add_argument("--duracao", type=float, default=3.0)
ap.add_argument("--zappy", default="720,250,300")
a = ap.parse_args()

T = a.duracao
c = Cena("Capa · abertura", 0, T, a.base, a.blocos, a.saida)
# A capa no lugar do fundo da cena, com um zoom bem lento a partir do meio de cima.
c.nos = []
c.trilhas = []
aid, w, h = c.imagem(a.arte)
capa = {"id": nid(), "name": "Fundo · capa do curso", "tag": "image", "assetId": aid,
        "attrs": {"x": "0", "y": "0", "width": "1920", "height": "1080"}, "text": "", "children": [],
        "transform": tf(), "visible": True, "locked": False}
g = c.grupo("Fundo · capa", 960, 400, [dict(capa, transform=tf(-960, -400))], op=100)
c.nos.append(g)
for p in ("sx", "sy"):
    c.trilha(g, p, [(0, 1.0, VAIVEM), (T, 1.04, None)])

# O cartão verde com o selo e o título (a última palavra no marca-texto).
palavras = a.titulo.split()
linha1, chave = " ".join(palavras[:-1]), palavras[-1]
kicker = f"Aula {int(a.aula)} · Parte {int(a.parte)}"
kw = medir(c, kicker, 28) + 60
# O cartão na largura do título (mais o respiro), nunca passando da área livre. A palavra-chave no marca-texto fica
# numa linha própria, com entrelinha que deixa a caixa amarela longe das letras de cima (Helena, 27/11/2026), e o
# cartão cresce para caber a caixa inteira com respiro embaixo.
# Regra dos textos em card (Helena, 28/11/2026): o texto fica na área útil, com margem de 48 px ou 6% da largura; o
# começo do título que não cabe quebra em palavras inteiras (o marca-texto segue na linha própria, inteiro na área).
tam = 104
CX = 96
LARG_MAX = 1180
pad = tam * 0.16
marca_w = medir(c, chave, tam) + pad  # da letra até o fim da caixa amarela (ela começa pad antes da letra)
precisa = max(medir(c, linha1, tam) if linha1 else 0, marca_w)
CW = min(LARG_MAX, max(700, largura_card(precisa)))
M = margem_card(CW)
linhas, tam1 = encaixar_texto(c, linha1, tam, CW - 2 * M) if linha1 else ([], tam)
yk = 196 + len(linhas) * tam * ENTRELINHA_MARCA
# Título em mais de uma linha: um respiro a mais antes do marca-texto, que encostava na vírgula de "desafio, com"
# (Jardim A2P1, "O mesmo desafio, com profundidade", 29/11/2026).
if len(linhas) > 1:
    yk += 0.18 * tam
CH = round(yk + caixa_marca(c, tam)[1] + 52)
CY = 992 - CH
filhos = [c.rect("degrau", 0, 9, CW, CH, "#075A3D", rx=36), c.rect("fundo", 0, 0, CW, CH, "#0B7A54", rx=36),
          c.rect("selo degrau", M, 44, kw, 52, AMARELO_DEGRAU, rx=26), c.rect("selo", M, 40, kw, 52, AMARELO, rx=26),
          c.texto("selo texto", kicker, M + kw / 2, 66 + linha_de_base(c, 28), 28, TINTA, ancora="middle")]
if linhas:
    t = c.texto("texto", "\n".join(linhas), M, 196, tam1, BRANCO)
    if len(linhas) > 1:
        t["textLayout"] = {"lineHeight": ENTRELINHA_MARCA}
    filhos.append(t)
filhos.append(marca_texto(c, chave, M - pad, yk, tam, nome="Título · marca")[0])
cartao = c.grupo("Título da parte", CX, CY, filhos)
c.nos.append(cartao)
c.mostra(cartao, 0.15, None, sobe=24)

# A capa com o Zappy desenhado (o Cadê) recebe o balão na cabeça dele; nas outras, o Zappy de verdade entra para falar.
CAPAS_COM_ZAPPY = {"capa-cade"}
if a.arte in CAPAS_COM_ZAPPY:
    px, py = (float(v) for v in a.ponta.split(","))
else:
    zx, zy, zh = (float(v) for v in a.zappy.split(","))
    _, (px, py) = zappy_vivo(c, "falando", zx, zy, zh, 0.3, None, falas=[(0.5, T - 0.2)])
# A faixa da apresentadora fica livre: nada passa de x 1320 além da capa. O corpo do balão vai de px - along·w a
# px + (1 - along)·w, com w = linha + margem do card (largura_card); a linha mais larga encolhe para o balão caber
# (Farol A3P4, 28/11/2026: "Bora deixar o jogo com a sua cara?" ia até x 1352).
LIVRE, ALONG = 1320, 0.12
maxw = min(440, (LIVRE - 4 - px) / (1 - ALONG) - 98)
balao_fala(c, "Chamada", a.fala, (px, py), 0.5, None, tam=46, maxw=maxw, along=ALONG)

c.salvar("capa-abertura", refazer=True)
