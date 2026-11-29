"""Acalma o Zappy "falando" de peças já geradas, sem gerar a cena de novo: o braço parado também não gira e as asas
só tremulam (zappy_kit: `leve` e ASAS). Na capa do Farol, o giro do braço sem a deformação e as asas batendo 35
graus atrás dos ombros pareciam o ombro deslocando para cima e para baixo (Helena, 29/11/2026).

Mexe só nas animações "Zappy · voar falando" e "Zappy · voar calado" de cada .edisvg; o resto do arquivo fica
igual. Rodar de novo não muda nada (as asas já acalmadas não encolhem outra vez). Depois: render_velho.py na pasta das
peças, renderizar-pecas.mjs, abrir a edição pronta, salvar e empacotar.

Uso: acalmar_zappy.py <peça.edisvg> [...]    imprime o que mudou em cada peça
"""
import json
import sys

from zappy_kit import ASAS

ANIMS = ("Zappy · voar falando", "Zappy · voar calado")
# O giro das asas no original vai de -10 a 25 (35 graus); acalmado, fica com cerca de 12.
GIRO_ORIGINAL = 30


def acalmar(caminho):
    d = json.load(open(caminho, encoding="utf8"))
    art = next((a for a in d["artboards"] if a.get("name") == "Zappy · falando"), None)
    if not art:
        return None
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
            if nomes.get(t["targetId"], "").startswith("Asa") and t.get("property") == "rotation":
                vals = [k["value"] for k in t["keys"]]
                if max(vals) - min(vals) < GIRO_ORIGINAL:
                    continue
                meio = (max(vals) + min(vals)) / 2
                for k in t["keys"]:
                    k["value"] = round(meio + (k["value"] - meio) * ASAS, 2)
                asas += 1
    if bracos or asas:
        open(caminho, "w", encoding="utf8").write(json.dumps(d, ensure_ascii=False))
    return bracos, asas


if __name__ == "__main__":
    for arq in sys.argv[1:]:
        r = acalmar(arq)
        if r is None:
            print(f"{arq}: sem o Zappy falando")
        else:
            print(f"{arq}: {r[0]} trilha(s) do braço tiradas, {r[1]} trilha(s) das asas acalmadas")
