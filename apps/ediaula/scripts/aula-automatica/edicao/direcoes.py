"""O aventureiro 3D virado para o lado em que anda, nas peças já feitas (02/12/2026).

As cenas da Ilha do Farol, e as da Aula 2 do Jardim Secreto e do Moedas no caminho, feitas antes de 02/12/2026
usavam só o aventureiro de frente: andando para o lado ou para o fundo, ele continuava de frente. As cenas novas já
saem viradas para o rumo (a Personagem de ilha_cena.py, REGRAS.md seção 11); este script corrige as peças prontas
(.edisvg), sem refazer a cena. As imagens das oito direções ficam numa
pasta por direção (aventureiro-3d/<direção>/aventureiro-<direção>-parado.png e -andando-1 a 4.png), em 600 x 800,
com os pés no mesmo ponto das de frente; as de frente são as mesmas, pixel por pixel, que as cenas já usam.

A direção sai do caminho dos pés no chão em perspectiva do ilha_cena.chao (430 no fundo, 1040 na frente; o meio
em x 665): o deslocamento para o lado é medido na largura do chão naquela altura, e o para o fundo, na mesma
medida. Oito setores de 45 graus, como as setas do jogo (duas setas juntas: a diagonal).

Uso: direcoes.py <pasta aventureiro-3d> <peça.edisvg> ...
  troca, em cada grupo com aventureiro-parado e aventureiro-andando-1 a 4, os quadros de cada trecho pelos da
  direção daquele trecho (parado: o lado do último trecho andado; antes do primeiro, de frente). Regrava a peça
  e imprime o que mudou. Uma peça já trocada, ou em que ele só anda de frente, fica como está.
"""

import base64
import hashlib
import json
import math
import os
import struct
import sys
import uuid

DIRECOES = ["frente", "frente-direita", "direita", "costas-direita", "costas", "costas-esquerda", "esquerda",
            "frente-esquerda"]
QUADROS = ["parado"] + [f"andando-{k}" for k in range(1, 5)]
PE = (299, 645)  # os pés do aventureiro no PNG de 600 x 800 (ilha_cena.PE)
CHAO_FUNDO, CHAO_FRENTE, CHAO_MEIO = 430, 1040, 665
LARGURA_FUNDO, LARGURA_FRENTE = 570, 1170
PARADO_NO_LUGAR = 0.02  # menos que isto (na largura do chão) é andar sem sair do lugar


def nome_quadro(direcao, quadro):
    """O nome da imagem: as de frente mantêm o nome que as cenas sempre usaram."""
    return f"aventureiro-{quadro}" if direcao == "frente" else f"aventureiro-{direcao}-{quadro}"


def _largura(y):
    return LARGURA_FUNDO + (LARGURA_FRENTE - LARGURA_FUNDO) * (y - CHAO_FUNDO) / (CHAO_FRENTE - CHAO_FUNDO)


def direcao(de, para):
    """A direção de quem anda dos pés em de = (x, y) até para = (x, y), na tela da cena; None quando quase não
    sai do lugar."""
    lado = (para[0] - CHAO_MEIO) / _largura(para[1]) - (de[0] - CHAO_MEIO) / _largura(de[1])
    frente = (para[1] - de[1]) / _largura((de[1] + para[1]) / 2)
    if math.hypot(lado, frente) < PARADO_NO_LUGAR:
        return None
    angulo = math.degrees(math.atan2(lado, frente))  # 0 vem para a frente, 90 vai para a direita
    return DIRECOES[round(angulo / 45) % 8]


# ── As peças já feitas (.edisvg) ─────────────────────────────────────────────────────────────────────────────
def _nos(lista):
    for n in lista:
        yield n
        yield from _nos(n.get("children", []))


def _valor(keys, frame, base):
    """O valor da trilha no quadro (as trilhas de opacidade dos quadros são lineares)."""
    if not keys:
        return base
    if frame <= keys[0]["frame"]:
        return keys[0]["value"]
    for a, b in zip(keys, keys[1:]):
        if a["frame"] <= frame <= b["frame"]:
            if b["frame"] == a["frame"]:
                return b["value"]
            return a["value"] + (b["value"] - a["value"]) * (frame - a["frame"]) / (b["frame"] - a["frame"])
    return keys[-1]["value"]


def _ordenadas(trilha):
    return sorted(trilha["keys"], key=lambda k: k["frame"]) if trilha else []


def _trechos(passo, trilhas, total):
    """Os trechos andados [(início, fim), ...] em quadros: onde algum quadro do passo aparece (vãos de um quadro
    entre um passo e outro não separam trechos)."""
    vis = []
    for no in passo:
        keys = _ordenadas(trilhas.get((no["id"], "opacity")))
        ini = None
        for f in range(total + 1):
            v = _valor(keys, f, no["transform"]["opacity"]) > 50
            if v and ini is None:
                ini = f
            if not v and ini is not None:
                vis.append((ini, f))
                ini = None
        if ini is not None:
            vis.append((ini, total))
    trechos = []
    for a, b in sorted(vis):
        if trechos and a <= trechos[-1][1] + 1:
            trechos[-1][1] = max(trechos[-1][1], b)
        else:
            trechos.append([a, b])
    return trechos


def _pes(grupo, trilhas, frame):
    t = grupo["transform"]
    x = _valor(_ordenadas(trilhas.get((grupo["id"], "x"))), frame, t["x"])
    y = _valor(_ordenadas(trilhas.get((grupo["id"], "y"))), frame, t["y"])
    s = _valor(_ordenadas(trilhas.get((grupo["id"], "sx"))), frame, t["sx"])
    return x + PE[0] * s, y + PE[1] * s


def _chaves(serie):
    """Uma trilha linear com o mínimo de chaves que passa por todos os valores por quadro de serie."""
    keys = []
    for f, v in enumerate(serie):
        meio = 0 < f < len(serie) - 1
        if meio and serie[f] - serie[f - 1] == serie[f + 1] - serie[f]:
            continue
        keys.append({"id": f"key-{uuid.uuid4()}", "frame": f, "value": round(v, 3), "easing": "linear"})
    return keys


def _asset(pasta, direcao, quadro, assets):
    arq = os.path.join(pasta, direcao, f"aventureiro-{direcao}-{quadro}.png")
    dados = open(arq, "rb").read()
    aid = "asset-" + hashlib.sha256(dados).hexdigest()
    if not any(a["id"] == aid for a in assets):
        w, h = struct.unpack(">II", dados[16:24])
        assets.append({"id": aid, "name": f"aventureiro-{direcao}-{quadro}", "byteLength": len(dados),
                       "data": base64.b64encode(dados).decode(), "kind": "image", "mime": "image/png",
                       "width": w, "height": h})
    return aid


def trocar(doc, pasta):
    """Troca os quadros do aventureiro de cada grupo pelos da direção de cada trecho. Devolve uma linha por
    grupo trocado: o nome do grupo e as direções dos trechos."""
    feitos = []
    for ab in doc["artboards"]:
        for g in _nos(ab["scene"]["nodes"]):
            filhos = {c.get("name"): c for c in g.get("children", [])}
            if g.get("tag") != "g" or not all(f"aventureiro-{q}" in filhos for q in QUADROS):
                continue
            if any(c.get("name", "").startswith(f"aventureiro-{d}-") for c in g["children"] for d in DIRECOES):
                continue  # já trocado
            originais = {q: filhos[f"aventureiro-{q}"] for q in QUADROS}
            copias = {("frente", q): originais[q] for q in QUADROS}
            resumo = []
            for anim in doc["motion"]["animations"]:
                trilhas = {(t["targetId"], t["property"]): t for t in anim["tracks"]}
                total = anim["frames"]
                passo = [originais[q] for q in QUADROS[1:]]
                trechos = _trechos(passo, trilhas, total)
                if not trechos:
                    continue
                # O lado de cada trecho; andar sem sair do lugar mantém o lado em que ele já estava.
                lados, atual = [], "frente"
                for a, b in trechos:
                    atual = direcao(_pes(g, trilhas, a), _pes(g, trilhas, b)) or atual
                    lados.append(atual)
                if set(lados) == {"frente"}:
                    continue
                resumo += [f"{a / anim['fps']:.1f}-{b / anim['fps']:.1f}s {d}" for (a, b), d in zip(trechos, lados)]
                # Por quadro: o lado do passo (o do trecho em que está, ou o mais perto) e o do parado (o do último
                # trecho que já terminou).
                lado_passo, lado_parado = [], []
                for f in range(total + 1):
                    perto = min(range(len(trechos)), key=lambda i: 0 if trechos[i][0] <= f <= trechos[i][1]
                                else min(abs(f - trechos[i][0]), abs(f - trechos[i][1])))
                    lado_passo.append(lados[perto])
                    feitos_antes = [lados[i] for i, (a, b) in enumerate(trechos) if b <= f]
                    lado_parado.append(feitos_antes[-1] if feitos_antes else "frente")
                for q in QUADROS:
                    no = originais[q]
                    keys = _ordenadas(trilhas.get((no["id"], "opacity")))
                    if any(k.get("easing", "linear") != "linear" for k in keys):
                        raise ValueError(f"{g['name']}: a opacidade de {no['name']} não é linear")
                    serie = [_valor(keys, f, no["transform"]["opacity"]) for f in range(total + 1)]
                    lado = lado_parado if q == "parado" else lado_passo
                    # As de frente também: os originais passam a aparecer só nos trechos de frente.
                    for d in sorted(set(lados) | {"frente"}, key=DIRECOES.index):
                        if (d, q) not in copias:
                            copia = json.loads(json.dumps(no))
                            copia.update({"id": f"node-{uuid.uuid4()}", "name": nome_quadro(d, q),
                                          "assetId": _asset(pasta, d, q, doc["assets"])})
                            copia["transform"]["opacity"] = 0
                            g["children"].append(copia)
                            copias[(d, q)] = copia
                        alvo = copias[(d, q)]
                        chaves = _chaves([v if lado[f] == d else 0 for f, v in enumerate(serie)])
                        t = trilhas.get((alvo["id"], "opacity"))
                        if t:
                            t["keys"] = chaves
                        else:
                            t = {"id": f"track-{uuid.uuid4()}", "targetId": alvo["id"], "property": "opacity",
                                 "keys": chaves}
                            anim["tracks"].append(t)
                            trilhas[(alvo["id"], "opacity")] = t
            if resumo:
                feitos.append(f"{g['name']}: " + ", ".join(resumo))
    return feitos


if __name__ == "__main__":
    pasta = sys.argv[1]
    for arq in sys.argv[2:]:
        doc = json.load(open(arq, encoding="utf-8"))
        feitos = trocar(doc, pasta)
        if feitos:
            with open(arq, "w", encoding="utf-8", newline="") as f:
                json.dump(doc, f)
        print(f"{os.path.basename(arq)}: " + ("; ".join(feitos) if feitos else "sem troca"))
