"""As artes de um curso em PNG, tiradas do projeto do Estúdio da preparação do curso, para as animações (28/11/2026).

    python -X utf8 artes_do_projeto.py <projeto-final.szproject.json> <pasta de saída> [nome ...]

Todo curso tem, na pasta da preparação no Sistema Zero (docs/aulas-interativas/<linha>/<curso>/), o projeto do Estúdio
com as artes do jogo dentro, como imagem embutida (dataUrl, SVG ou PNG em base64). É dali que as animações pegam as
artes: um curso novo não tem um .edisvg anterior (Helena, 28/11/2026). Cada arte sai em PNG com fundo transparente,
desenhada no Chrome local: os sprites com 512 px de lado (o primeiro quadro da folha) e os cenários com 1440 px de
largura. Sem nomes, saem todas as imagens do projeto. Generaliza o exemplos/moedas-artes-2d.py.
"""
import base64
import json
import os
import struct
import sys

from playwright.sync_api import sync_playwright

PROJETO, SAIDA = sys.argv[1], sys.argv[2]
NOMES = sys.argv[3:]
os.makedirs(SAIDA, exist_ok=True)
assets = {a["name"]: a for a in json.load(open(PROJETO, encoding="utf8"))["assets"]
          if (a.get("kind") or a.get("type")) == "image" and a.get("dataUrl")}
faltam = [n for n in NOMES if n not in assets]
if faltam:
    sys.exit(f"o projeto não tem estas artes: {faltam}; tem {sorted(assets)}")


def png_limpo(caminho):
    """Só os pedaços que o EdiSVG aceita num PNG embutido."""
    aceitos = {b"IHDR", b"PLTE", b"IDAT", b"IEND", b"tRNS", b"sRGB", b"gAMA"}
    dados = open(caminho, "rb").read()
    partes, i = [dados[:8]], 8
    while i < len(dados):
        n, tipo = struct.unpack(">I4s", dados[i:i + 8])
        if tipo in aceitos:
            partes.append(dados[i:i + 12 + n])
        i += 12 + n
    open(caminho, "wb").write(b"".join(partes))


with sync_playwright() as pw:
    nav = pw.chromium.launch(executable_path="C:/Program Files/Google/Chrome/Application/chrome.exe", headless=True)
    for nome in NOMES or sorted(assets):
        a = assets[nome]
        url = a["dataUrl"]
        w, h = float(a["width"]), float(a["height"])
        quadro = (a.get("sprite") or {}).get("frameW")
        if quadro:
            k = 512 / quadro
            vw, vh = 512, round((a["sprite"].get("frameH") or quadro) * k)
        elif max(w, h) <= 200:
            k = 512 / max(w, h)  # um sprite sem folha (chave, farol, barco): 512 px no lado maior
            vw, vh = round(w * k), round(h * k)
        else:
            k = 1440 / w
            vw, vh = 1440, round(h * k)
        pag = nav.new_page(viewport={"width": vw, "height": vh})
        # A imagem na escala k; o recorte da tela fica com o primeiro quadro da folha.
        pag.set_content('<html><body style="margin:0;background:transparent">'
                        f'<img src="{url}" style="display:block;width:{w}px;height:{h}px;transform-origin:0 0;'
                        f'transform:scale({k})"></body></html>')
        pag.wait_for_timeout(200)
        destino = os.path.join(SAIDA, f"{nome}.png")
        pag.screenshot(path=destino, omit_background=True, clip={"x": 0, "y": 0, "width": vw, "height": vh})
        png_limpo(destino)
        pag.close()
        print(nome, vw, "x", vh)
    nav.close()
