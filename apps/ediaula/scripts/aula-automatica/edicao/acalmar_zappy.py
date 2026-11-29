"""Acerta o Zappy "falando" de peças já geradas, sem gerar a cena de novo: o braço direito parado e preso ao corpo
(zappy_kit.prender_bracos), sem o giro do aceno, e as asas batendo como no original. Na capa do Farol, o braço solto
ficava parado enquanto o corpo voava, e parecia o braço inteiro mudando de altura (Helena, 29/11/2026). Num
primeiro acerto, as asas tinham ficado com menos giro ou paradas; aqui elas voltam ao bater do arquivo do Zappy.

Mexe só na prancheta "Zappy · falando" e nas animações "Zappy · voar falando" e "Zappy · voar calado"; o resto do
arquivo fica igual. Rodar de novo não muda nada. Depois: render_velho.py na pasta das peças, renderizar-pecas.mjs
(caminho D:/..., não /d/...), abrir a edição pronta, salvar e empacotar.

Uso: acalmar_zappy.py <peça.edisvg> [...]    imprime o que mudou em cada peça
"""
import json
import sys

from zappy_kit import _VOO, _fonte, prender_bracos

ANIMS = ("Zappy · voar falando", "Zappy · voar calado")


def asas_originais():
    """{nome da asa: [valores das chaves de rotação]} da animação de voo do arquivo do Zappy."""
    d, art = _fonte("falando")
    nomes = {}

    def nomeia(no):
        nomes[no["id"]] = no.get("name", "")
        for f in no.get("children", []):
            nomeia(f)

    for no in art["scene"]["nodes"]:
        nomeia(no)
    voo = next(a for a in d["motion"]["animations"] if a["name"] == _VOO)
    return {nomes[t["targetId"]]: [k["value"] for k in t["keys"]] for t in voo["tracks"]
            if nomes.get(t["targetId"], "").startswith("Asa") and t.get("property") == "rotation"}


def acalmar(caminho, originais):
    d = json.load(open(caminho, encoding="utf8"))
    art = next((a for a in d["artboards"] if a.get("name") == "Zappy · falando"), None)
    if not art:
        return None
    presos = prender_bracos(art)
    nomes = {}

    def nomeia(no):
        nomes[no["id"]] = no.get("name", "")
        for f in no.get("children", []):
            nomeia(f)

    for no in art["scene"]["nodes"]:
        nomeia(no)
    bracos = asas = 0
    for an in d["motion"]["animations"]:
        if an["name"] not in ANIMS:
            continue
        antes = len(an["tracks"])
        an["tracks"] = [t for t in an["tracks"] if not nomes.get(t["targetId"], "").startswith("Braço")]
        bracos += antes - len(an["tracks"])
        for t in an["tracks"]:
            orig = originais.get(nomes.get(t["targetId"], ""))
            if orig and t.get("property") == "rotation" and len(orig) == len(t["keys"]):
                if [k["value"] for k in t["keys"]] != orig:
                    for k, v in zip(t["keys"], orig):
                        k["value"] = v
                    asas += 1
    if presos or bracos or asas:
        open(caminho, "w", encoding="utf8").write(json.dumps(d, ensure_ascii=False))
    return presos, bracos, asas


if __name__ == "__main__":
    originais = asas_originais()
    for arq in sys.argv[1:]:
        r = acalmar(arq, originais)
        if r is None:
            print(f"{arq}: sem o Zappy falando")
        else:
            print(f"{arq}: {r[0]} braço(s) preso(s) ao corpo, {r[1]} trilha(s) do aceno tiradas, "
                  f"{r[2]} trilha(s) das asas de volta ao original")
