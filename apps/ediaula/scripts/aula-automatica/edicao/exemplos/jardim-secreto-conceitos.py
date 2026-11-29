"""Cenas de O Jardim Secreto no kit aprovado (29/11/2026), o molde da Ilha do Farol: o fundo do curso (o jardim em
silhueta coral que a Helena mandou, artes/fundo-jardim.png), título solto com marca-texto, cada coisa na palavra da
fala, o Zappy de verdade e o jogo 2D desenhado com as artes do jogo (jardim_cena: o painel, o aventureiro, o regador,
a flor fechada e a aberta, o aviso do alto do jogo). Substitui, na Aula 1, as cenas de jardim-conceitos.py (24/11).

A missão do Faísca não monta blocos no vídeo (memória "Missão do posto"): as cenas mostram o que o jogo precisa
fazer e em que aula da Chave do Farol a criança aprendeu, sem dica e sem quiz. No fim (Parte 5), as três etapas
aparecem como três cartões com figuras (andar; o regador e a flor; um lugar novo), todas com o selo de feita. A frase
que abre as Partes 2 a 4 ("Primeira etapa...") fica embaixo da capa: ali não tem cena.

Debinha (Partes 1 e 3): enquanto ela fala, grande à esquerda (até x ~900), a cena usa só a coluna da direita
(x ~1100), sem título.

Uso: jardim-secreto-conceitos.py <aula> <parte> <base.edisvg> <pasta dos blocos> <pasta de saída (pecas da parte)>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edisvg_cena import SUAVE, TINTA, Cena, nid  # noqa: E402
from ilha_cena import aperta, tecla, variavel  # noqa: E402
import jardim_cena as jc  # noqa: E402
from jardim_cena import aviso2d, flor2d, painel2d, personagem2d, regador2d  # noqa: E402
from kit_cena import cartao, largura_comum, moldura, raios, rotulo, selo, seta, titulo, trilha  # noqa: E402
from tempos_da_voz import Voz  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402

AULA, PARTE = int(sys.argv[1]), int(sys.argv[2])
BASE, BLOCOS, SAIDA = sys.argv[3:6]
voz = Voz.da_parte("jardim", AULA, PARTE)
fim_anterior = 0.0
numero = 0
# O começo da cena da vez: na voz (pode cair embaixo da capa) e na tela (depois da capa).
inicio_na_voz = inicio_na_tela = 0.0
FUNDO = "fundo-jardim"
# A capa cobre os primeiros 3 s; a cena começa no fim dela.
FIM_DA_CAPA = 3.0
# A coluna da direita, livre da Debinha e da faixa da apresentadora (x 1320).
COLUNA = 1100
CHAVE = "curso-chave-do-farol"
AVISO_INICIO = "Recolha o regador e leve o personagem até a flor."
AVISO_PEGOU = "Você pegou o regador!"
AVISO_FALTA = "Falta o regador! Volte e pegue."
AVISO_ABRIU = "A flor abriu! Você conseguiu!"
# O jogo 2D no painel, em coordenadas do jogo (960 x 600): canto de cima à esquerda e largura. Bem maiores que no
# jogo (72, 60 e 96 px): nos tamanhos de lá, no painel de 1100 px, o aventureiro tinha uns 60 px e o regador sumia
# (Jardim A1, 29/11/2026). As artes do aventureiro e da menina têm só 44% de largura útil.
PERSONAGEM_2D, REGADOR_2D, FLOR_2D = (40, 200, 220), (320, 60, 150), (700, 150, 200)
jc.PERSONAGEM_2D, jc.REGADOR_2D, jc.FLOR_2D = PERSONAGEM_2D, REGADOR_2D, FLOR_2D
# Onde o aventureiro pára: no regador (por cima dele, encostando) e na frente da flor.
NO_REGADOR, NA_FLOR = (300, 40), (520, 180)


def cena(nome, comeco, final, colar=False, recua=0.0):
    """colar: a cena começa onde a anterior acaba. recua: segundos antes da palavra `comeco` (a frase da Debinha
    começa com "E se", que a transcrição ouve mal)."""
    global fim_anterior, inicio_na_voz, inicio_na_tela
    t0, t1 = voz.trecho(comeco, final, depois=fim_anterior)
    inicio_na_voz = t0
    t0 = max(t0 - recua, FIM_DA_CAPA)
    # Menos de 1,5 s de tela entre duas cenas, ou entre a capa e a primeira, vira uma piscada: a cena encosta.
    if fim_anterior and (colar or 0 < t0 - fim_anterior < 1.5):
        t0 = fim_anterior
    elif not fim_anterior and 0 < t0 - FIM_DA_CAPA < 1.5:
        t0 = FIM_DA_CAPA
    fim_anterior = t1
    inicio_na_tela = t0
    return Cena(f"Conceito · {nome}", t0, t1, BASE, BLOCOS, SAIDA, fundo=FUNDO), t0, t1


def salvar(c, slug):
    global numero
    numero += 1
    c.salvar(f"conceito-{numero}-{slug}")


def p(frase, depois):
    """A palavra dita depois de `depois`. Uma palavra dita ainda embaixo da capa conta como o começo da cena."""
    return max(voz.palavra(frase, min(depois, inicio_na_voz) if depois <= inicio_na_tela else depois),
               inicio_na_tela + 0.3)


def figura_solta(c, nome, arq, cx, cy, lado, t0, t1, pop=True):
    """Uma arte solta na cena, centrada em (cx, cy), com `lado` px de largura."""
    aid, pw, ph = c.imagem(arq)
    s = lado / pw
    img = {"id": nid(), "name": arq, "tag": "image", "assetId": aid,
           "attrs": {"x": "0", "y": "0", "width": str(pw), "height": str(ph)}, "text": "", "children": [],
           "transform": {"x": 0, "y": 0, "rotation": 0, "sx": 1, "sy": 1, "opacity": 100}, "visible": True,
           "locked": False}
    g = c.grupo(nome, cx - lado / 2, cy - ph * s / 2, [img], op=0, s=s)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=pop)
    return g


def arte_do_curso(c, arq, x, y, largura, t0, t1):
    """A arte da capa de um curso num cartão branco."""
    _, w, _ = c.imagem(arq)
    g, _ = c.bloco(arq, x, y, largura / w, fundo=jc.BRANCO, pad=12)
    c.mostra(g, t0, t1, pop=True)
    return g


def pega(c, g, t):
    """O regador pego: cresce um pouco enquanto some (o vis dele acaba em t)."""
    e = g["transform"]["sx"]
    for prop in ("sx", "sy"):
        c.trilha(g, prop, [(t - 0.3, e, SUAVE), (t, 1.4 * e, None)])


def tela(x, y):
    """Do jogo (960 x 600) para a cena."""
    return jc.gx(x), jc.gy(y)


PROPORCAO = {"flor": 600 / 480, "regador": 352 / 400}


def centro(sprite, w, arte):
    """O centro de um sprite do jogo (canto de cima à esquerda e largura) na cena, com a proporção da arte."""
    x, y = sprite[0], sprite[1]
    return tela(x + w / 2, y + w * PROPORCAO[arte] / 2)


def setas_do_jogo(c, t0, t1, seguros=()):
    """As quatro setas no canto de baixo do jogo, em cruz como no jogo pronto. seguros = [(seta, de, até), ...]:
    a seta afunda enquanto está segura e ganha a moldura amarela."""
    s = 0.8
    cx, cy = tela(480, 525)
    passo = 104 * s
    lugares = {"cima": (cx, cy - passo * 0.95), "esq": (cx - passo, cy), "baixo": (cx, cy), "dir": (cx + passo, cy)}
    teclas = {}
    for k, (nome, (x, y)) in enumerate(lugares.items()):
        g = tecla(c, f"Seta {nome}", x, y, seta=nome, s=s)
        c.mostra(g, t0 + 0.06 * k, t1)
        teclas[nome] = g
    por_seta = {}
    for nome, a, b in seguros:
        por_seta.setdefault(nome, []).append((a, b))
    for nome, faixas in por_seta.items():
        ch = []
        for a, b in faixas:
            ch += [(a - 0.06, s, None), (a + 0.06, 0.82 * s, None), (b, 0.82 * s, None), (b + 0.12, s, None)]
        for prop in ("sx", "sy"):
            c.trilha(teclas[nome], prop, ch)
        x, y = lugares[nome]
        for k, (a, b) in enumerate(faixas):
            moldura(c, f"Seta {nome} · {k + 1}", x - 56 * s, y - 52 * s, x + 56 * s, y + 52 * s, a - 0.05, b + 0.2,
                    piscadas=1)
    return teclas


ETAPAS = [(300, "Andar"), (680, "O regador e a flor"), (1060, "Um lugar novo")]


def etapas(c, ativa, t0, t1, feitas=(), t_feitas=None):
    """As três etapas da missão em três cartões com figuras: 1 o aventureiro, 2 o regador e a flor, 3 o regador com
    a trilha até o lugar novo. A etapa ativa ganha a moldura; as feitas, o selo verde."""
    y0, y1 = 420, 760
    for k, (cx, _) in enumerate(ETAPAS):
        cartao(c, f"Etapa {k + 1}", cx - 160, y0, cx + 160, y1, t0 + 0.15 * k, t1)
    # A moldura da etapa da vez fica atrás do número e das figuras (na frente, cortava o número).
    cx = ETAPAS[ativa - 1][0]
    moldura(c, f"Etapa {ativa} · agora", cx - 176, y0 - 16, cx + 176, y1 + 16, t0 + 0.6, t1, piscadas=2)
    for k, (cx, _) in enumerate(ETAPAS):
        n = k + 1
        tk = t0 + 0.15 * k
        rotulo(c, f"Etapa {n}", str(n), cx, y0 - 10, tk + 0.1, t1, estilo="acao", tam="m")
        if n == 1:
            figura_solta(c, "Etapa 1 · aventureiro", "aventureiro", cx, 590, 320, tk + 0.15, t1)
        elif n == 2:
            figura_solta(c, "Etapa 2 · regador", "regador-azul", cx - 62, 640, 130, tk + 0.15, t1)
            figura_solta(c, "Etapa 2 · flor", "flor-aberta", cx + 70, 590, 130, tk + 0.2, t1)
        else:
            figura_solta(c, "Etapa 3 · regador antigo", "regador-azul", cx - 80, 660, 90, tk + 0.15, t1)
            trilha(c, "Etapa 3", (cx - 40, 620), (cx, 520), (cx + 40, 560), tk + 0.2, t1, n=6, r=6)
            figura_solta(c, "Etapa 3 · regador novo", "regador-azul", cx + 72, 560, 120, tk + 0.3, t1)
    for n in feitas:
        selo(c, f"Etapa {n} · feita", ETAPAS[n - 1][0] + 128, y1 - 20, t_feitas or t0 + 0.7, t1)


def onde_aprendeu(c, t0, t1, itens, t_volte):
    """A arte da capa da Chave do Farol e, ao lado, as pílulas da aula e das partes, cada uma na sua palavra.
    itens = [(tempo, texto, estilo), ...]. No "volte lá", a seta volta para a capa."""
    titulo(c, [("Você já ", False), ("aprendeu", True)], t0 + 0.05, t_volte - 0.05)
    titulo(c, [("Volte ", False), ("lá", True)], t_volte, t1)
    arte_do_curso(c, CHAVE, 110, 380, 520, t0 + 0.1, t1)
    larg = 580
    y = 400
    for k, (t, texto, estilo) in enumerate(itens):
        rotulo(c, f"Onde · {k + 1}", texto, 970, y, t, t1, estilo=estilo, largura=larg)
        y += 150 if estilo == "termo" and len(texto) > 22 else 130
    # "Volte lá": a capa do curso pisca.
    moldura(c, "Volte lá", 96, 366, 668, 732, t_volte + 0.05, t1, piscadas=3)


# ── Aula 1 ─────────────────────────────────────────────────────────────────────────────────────────────────


def a1p1():
    """Jardim A1P1: o título sobre o jogo pronto, a missão (pegar o regador e chegar na flor), a pergunta da Debinha,
    a tecla R, quem programa é você, onde você aprendeu, 2D agora e 3D na próxima aula."""
    # 1. O título O Jardim Secreto sobre a cena inicial do jogo pronto (o roteiro pede).
    c, t0, t1 = cena("O Jardim Secreto", "Você já criou", "O Jardim Secreto!")
    t_missao = p("missão do Faísca", t0)
    t_jardim = p("criar O Jardim Secreto", t_missao)
    titulo(c, [("Sua ", False), ("missão", True)], t0 + 0.05, t_jardim - 0.05)
    titulo(c, [("O Jardim ", False), ("Secreto", True)], t_jardim, t1)
    painel2d(c, t0 + 0.05, t1)
    regador2d(c, t0 + 0.2, None, t1)
    flor2d(c, t0 + 0.25, None, t1)
    personagem2d(c, t0 + 0.3, t1, [(t0, *PERSONAGEM_2D[:2])])
    rotulo(c, "Missão do Faísca", "Missão do Faísca", 660, 900, t_missao, t1, estilo="acao", tam="g")
    salvar(c, "o-jardim-secreto")

    # 2. A missão: a flor fechada; o personagem pega o regador e chega na flor, e ela abre.
    c, t0, t1 = cena("A missão", "No jardim tem uma flor fechada", "depois chegar até a flor.")
    t_fechada = p("flor fechada", t0)
    t_abrir = p("Para ela abrir", t_fechada)
    t_pegar = p("pegar o regador", t_abrir)
    t_chegar = p("chegar até a flor", t_pegar)
    titulo(c, [("Uma flor ", False), ("fechada", True)], t0 + 0.05, t_pegar - 0.05)
    titulo(c, [("Pegue o ", False), ("regador", True)], t_pegar, t_chegar - 0.05)
    titulo(c, [("Chegue na ", False), ("flor", True)], t_chegar, t1)
    painel2d(c, t0 + 0.05, t1)
    t_pega = t_pegar + 0.9
    t_abre = min(t_chegar + 0.9, t1 - 0.6)
    r = regador2d(c, t0 + 0.15, t_pega, t1)
    pega(c, r, t_pega)
    personagem2d(c, t0 + 0.2, t1, [(t_pegar + 0.1, *PERSONAGEM_2D[:2]), (t_pega, *NO_REGADOR), (t_chegar, *NO_REGADOR),
                                   (t_abre, *NA_FLOR)])
    flor2d(c, t0 + 0.2, t_abre, t1)
    fx, fy = centro(FLOR_2D, FLOR_2D[2], "flor")
    moldura(c, "Flor fechada", fx - 105, fy - 150, fx + 105, fy + 150, t_fechada, t_abrir + 0.6, piscadas=2)
    rotulo(c, "Fechada", "Fechada", fx, fy + 215, t_fechada + 0.1, t_abre - 0.05, estilo="escuro")
    rotulo(c, "Abriu", "Abriu!", fx, fy + 215, t_abre, t1, estilo="reacao")
    salvar(c, "a-missao")

    # 3. A pergunta da Debinha (o regador antes, e a flor?), na coluna da direita e sem título; depois, isso a
    # criança descobre jogando, e outra partida é a tecla R.
    c, t0, t1 = cena("E se?", "pegar o regador antes", "toque na tecla R.", recua=0.5)
    t_flor = p("a flor abre", t0)
    t_deixo = p("Isso eu deixo", t_flor)
    t_outra = p("Para começar outra partida", t_deixo)
    figura_solta(c, "Regador · Debinha", "regador-azul", COLUNA, 440, 340, t0 + 0.1, t_deixo - 0.05)
    seta(c, "Depois", (COLUNA, 590), (COLUNA, 650), t0 + 0.6, t_deixo - 0.05)
    figura_solta(c, "Flor · Debinha", "flor-fechada", COLUNA, 830, 280, t_flor - 0.2, t_deixo - 0.05)
    rotulo(c, "Dúvida", "?", COLUNA - 190, 800, t_flor + 0.2, t_deixo - 0.05, estilo="escuro", tam="g")
    t0 = t_deixo
    t_r = p("tecla R", t_outra)
    titulo(c, [("Descubra ", False), ("jogando", True)], t0 + 0.05, t_outra - 0.05)
    titulo(c, [("Outra ", False), ("partida", True)], t_outra, t1)
    painel2d(c, t0 + 0.05, t1)
    regador2d(c, t0 + 0.15, None, t1)
    flor2d(c, t0 + 0.15, None, t1)
    personagem2d(c, t0 + 0.2, t1, [(t0, *NA_FLOR), (t_r + 0.15, *NA_FLOR), (t_r + 0.6, *PERSONAGEM_2D[:2])])
    zappy_vivo(c, "pensando", 740, 330, 200, t0 + 0.2, t_outra - 0.05)
    r = tecla(c, "Tecla R", 1110, 880, rotulo="R", s=1.8, cor="#7A2E2A")
    c.mostra(r, t_outra + 0.1, t1)
    aperta(c, r, [t_r + 0.05], s=1.8)
    moldura(c, "Tecla R", 1110 - 100, 880 - 94, 1110 + 100, 880 + 94, t_r - 0.05, t1, piscadas=1)
    salvar(c, "outra-partida")

    # 5. Uma missão diferente: quem programa é você; em cada parte, eu mostro e você programa.
    c, t0, t1 = cena("Quem programa", "Esta missão é diferente", "você programa no Estúdio.")
    t_quem = p("quem programa o jogo", t0)
    t_sem = p("sem eu montar", t_quem)
    t_cada = p("Em cada parte", t_sem)
    t_mostro = p("eu mostro", t_cada)
    t_voce = p("e você programa", t_mostro)
    titulo(c, [("Uma missão ", False), ("diferente", True)], t0 + 0.05, t_quem - 0.05)
    titulo(c, [("Quem programa é ", False), ("você", True)], t_quem, t_cada - 0.05)
    titulo(c, [("Em cada ", False), ("parte", True)], t_cada, t1)
    zappy_vivo(c, "falando", 150, 400, 330, t0 + 0.1, t_cada - 0.05)
    figura_solta(c, "Você", "menina-de-laco", 920, 560, 480, t_quem, t_cada - 0.05)
    rotulo(c, "Você programa", "Você programa", 920, 830, t_quem + 0.2, t_cada - 0.05, estilo="acao")
    rotulo(c, "Montar junto", "Montar junto", 330, 830, t_sem, t_cada - 0.05, estilo="escuro")
    selo(c, "Sem montar junto", 520, 790, t_sem + 0.25, t_cada - 0.05, ok=False)
    # Em cada parte: 1, eu mostro o jogo; 2, você programa.
    painel = arte_do_curso(c, "jardim-acolhedor", 130, 420, 480, t_mostro, t1)
    del painel
    rotulo(c, "Eu mostro", "Eu mostro", 370, 800, t_mostro + 0.15, t1, estilo="termo")
    seta(c, "Depois você", (650, 580), (760, 580), t_voce - 0.2, t1)
    figura_solta(c, "Você · Estúdio", "menina-de-laco", 1000, 560, 440, t_voce, t1)
    rotulo(c, "Você programa · 2", "Você programa", 1000, 800, t_voce + 0.15, t1, estilo="acao")
    salvar(c, "quem-programa")

    # 6. Você já sabe tudo: aprendeu na Chave do Farol; a aula de cada coisa; é só voltar lá.
    c, t0, t1 = cena("Você já sabe", "Você já sabe tudo o que precisa", "é só voltar lá.")
    t_chave = p("Chave do Farol", t0)
    t_digo = p("eu digo em qual aula", t_chave)
    t_voltar = p("é só voltar lá", t_digo)
    titulo(c, [("Você já ", False), ("sabe", True)], t0 + 0.05, t_digo - 0.05)
    titulo(c, [("Em qual ", False), ("aula", True)], t_digo, t_voltar - 0.05)
    titulo(c, [("É só ", False), ("voltar lá", True)], t_voltar, t1)
    arte_do_curso(c, CHAVE, 110, 380, 560, t0 + 0.1, t1)
    selo(c, "Já aprendeu", 640, 400, t_chave + 0.1, t1)
    larg = largura_comum(c, ["Aula 1", "Aula 2", "Aula 3"])
    for k in range(3):
        rotulo(c, f"Aula {k + 1}", f"Aula {k + 1}", 1000, 450 + 150 * k, t_digo + 0.2 + 0.25 * k, t1, estilo="acao",
               largura=larg)
    moldura(c, "Uma aula", 1000 - larg / 2 - 16, 600 - 62, 1000 + larg / 2 + 16, 600 + 62, t_digo + 1.0, t1,
            piscadas=2)
    seta(c, "Voltar lá", (860, 600), (720, 600), t_voltar + 0.1, t1)
    salvar(c, "voce-ja-sabe")

    # 7. Nesta aula, a tela plana (2D); na próxima, a profundidade (3D).
    c, t0, t1 = cena("2D e 3D", "Nesta aula, o jardim é numa tela plana", "em três dimensões.")
    t_duas = p("em duas dimensões", t0)
    t_prox = p("Na próxima", t_duas)
    t_tres = p("em três dimensões", t_prox)
    titulo(c, [("Tela ", False), ("plana", True)], t0 + 0.05, t_duas - 0.05)
    titulo(c, [("Duas ", False), ("dimensões", True)], t_duas, t_prox - 0.05)
    titulo(c, [("Três ", False), ("dimensões", True)], t_prox, t1)
    painel2d(c, t0 + 0.05, t_prox - 0.05)
    regador2d(c, t0 + 0.15, None, t_prox - 0.05)
    flor2d(c, t0 + 0.15, None, t_prox - 0.05)
    personagem2d(c, t0 + 0.2, t_prox - 0.05, [(t0, *PERSONAGEM_2D[:2])])
    rotulo(c, "2D", "2D", 660, 900, t_duas, t_prox - 0.05, estilo="acao", tam="g")
    arte_do_curso(c, "curso-jardim", 150, 340, 1000, t_prox, t1)
    seta(c, "Profundidade", (420, 860), (700, 560), t_prox + 0.4, t1)
    rotulo(c, "3D", "3D", 1000, 880, t_tres, t1, estilo="acao", tam="g")
    salvar(c, "2d-e-3d")


def a1p2():
    """Jardim A1P2: as setas no canto de baixo do jogo (segura e anda, solta e para), a borda e
    onde você aprendeu (Chave do Farol, Aula 1)."""
    c, t0, t1 = cena("As setas", "Nesta etapa, o seu jogo precisa fazer duas coisas", "quando solta, ele para.")
    t_prim = p("Primeira", t0)
    t_quatro = p("só nas quatro direções", t_prim)
    t_quando = p("Quando você segura uma seta", t_quatro)
    t_solta = p("e quando solta", t_quando)
    titulo(c, [("Duas ", False), ("coisas", True)], t0 + 0.05, t_prim - 0.05)
    titulo(c, [("1. As ", False), ("setas", True)], t_prim, t_quando - 0.05)
    titulo(c, [("Segura e ", False), ("anda", True)], t_quando, t_solta - 0.05)
    titulo(c, [("Solta e ", False), ("para", True)], t_solta, t1)
    painel2d(c, t0 + 0.05, t1)
    regador2d(c, t0 + 0.15, None, t1)
    flor2d(c, t0 + 0.15, None, t1)
    a, b = t_quando + 0.35, t_solta + 0.05
    personagem2d(c, t0 + 0.2, t1, [(a, 40, 200), (b, min(480, 40 + 220 * (b - a)), 200)])
    setas_do_jogo(c, t_prim + 0.2, t1, seguros=[("dir", a, b)])
    cx, cy = tela(480, 505)
    moldura(c, "Quatro direções", cx - 150, cy - 130, cx + 150, cy + 80, t_quatro, t_quando - 0.1, piscadas=2)
    salvar(c, "as-setas")

    c, t0, t1 = cena("A borda", "Segunda: o personagem não sai do jardim", "e consegue voltar.")
    t_borda = p("Quando chega na borda", t0)
    t_fica = p("ele fica ali", t_borda)
    t_volta = p("e consegue voltar", t_fica)
    titulo(c, [("2. Fica no ", False), ("jardim", True)], t0 + 0.05, t_borda - 0.05)
    titulo(c, [("A ", False), ("borda", True)], t_borda, t_volta - 0.05)
    titulo(c, [("E ", False), ("volta", True)], t_volta, t1)
    painel2d(c, t0 + 0.05, t1)
    regador2d(c, t0 + 0.15, None, t1)
    flor2d(c, t0 + 0.15, None, t1)
    ida0, ida1 = t0 + 0.6, t_borda + 0.2
    volta0, volta1 = t_volta + 0.1, min(t_volta + 1.1, t1 - 0.2)
    personagem2d(c, t0 + 0.2, t1, [(ida0, 240, 200), (ida1, -55, 200), (volta0, -55, 200), (volta1, 160, 200)])
    setas_do_jogo(c, t0 + 0.3, t1, seguros=[("esq", ida0, max(ida0 + 0.3, t_fica + 0.6)), ("dir", volta0, volta1)])
    bx, _ = tela(0, 0)
    _, by0 = tela(0, 0)
    _, by1 = tela(0, 600)
    borda = c.rect("Borda", bx - 7, by0 + 12, 14, by1 - by0 - 24, jc.AMARELO, rx=7, op=0)
    c.nos.append(borda)
    jc.vis(c, borda, [(t_borda, t_volta + 0.4)])
    rotulo(c, "Borda", "Borda", bx + 190, tela(0, 160)[1], t_borda + 0.1, t_volta + 0.4, estilo="acao")
    salvar(c, "a-borda")

    c, t0, t1 = cena("Onde você aprendeu", "Você já sabe fazer as duas coisas", "volte lá.")
    t_aula = p("Aula 1", t0)
    t_p1 = p("Faça o personagem andar", t_aula)
    t_p2 = p("Mantenha o personagem na tela", t_p1)
    t_volte = p("volte lá", t_p2)
    onde_aprendeu(c, t0, t1, [(t_aula, "Aula 1", "acao"), (t_p1, "Faça o personagem andar", "termo"),
                              (t_p2, "Mantenha o personagem na tela", "termo")], t_volte)
    salvar(c, "onde-aprendeu")


def a1p3():
    """Jardim A1P3: as quatro coisas (pegar, lembrar, sem o regador, com o regador),
    a pergunta da Debinha e onde você aprendeu (Chave do Farol, Aulas 2 e 3)."""
    # 1. Encosta no regador: ele some e o aviso conta.
    c, t0, t1 = cena("Pegar o regador", "Nesta etapa, o seu jogo precisa fazer quatro coisas",
                     "um aviso conta que ele pegou.")
    t_prim = p("Primeira", t0)
    t_some = p("o regador some", t_prim)
    t_aviso = p("e um aviso conta", t_some)
    titulo(c, [("Quatro ", False), ("coisas", True)], t0 + 0.05, t_prim - 0.05)
    titulo(c, [("1. Pegar o ", False), ("regador", True)], t_prim, t1)
    painel2d(c, t0 + 0.05, t1)
    r = regador2d(c, t0 + 0.15, t_some + 0.1, t1)
    pega(c, r, t_some + 0.1)
    personagem2d(c, t0 + 0.2, t1, [(t_prim + 0.2, *PERSONAGEM_2D[:2]), (t_some, *NO_REGADOR)])
    flor2d(c, t0 + 0.2, None, t1)
    aviso2d(c, [(t0 + 0.1, AVISO_INICIO), (t_aviso, AVISO_PEGOU)], t1)
    ax0, ay0 = tela(8, 8)
    ax1, ay1 = tela(952, 54)
    moldura(c, "Aviso", ax0, ay0, ax1, ay1, t_aviso + 0.05, t1, piscadas=2)
    salvar(c, "pegar-o-regador")

    # 2. O jogo lembra: uma memória de sim ou não, que começa em não e vira sim quando o regador some.
    c, t0, t1 = cena("O jogo lembra", "Segunda: o jogo lembra", "ele ainda não pegou.")
    t_comeco = p("No começo da partida", t0)
    t_ainda = p("ainda não pegou", t_comeco)
    titulo(c, [("2. O jogo ", False), ("lembra", True)], t0 + 0.05, t_comeco - 0.05)
    titulo(c, [("No ", False), ("começo", True)], t_comeco, t1)
    variavel(c, "Código · temRegador", "temRegador", 440, 640, [], w=640, t0=t0 + 0.15, t1=t1, cor_nome=TINTA)
    valores = [(t0 + 0.4, "não"), (t0 + 1.6, "sim"), (t_comeco + 0.1, "não")]
    for k, (t, texto) in enumerate(valores):
        fim = valores[k + 1][0] if k + 1 < len(valores) else t1 - 0.12
        v = c.texto(f"Código · temRegador · valor {k + 1}", texto, 440, 662, 64, TINTA, ancora="middle", op=0)
        c.nos.append(v)
        c.mostra(v, t, fim, pop=True)
    r = figura_solta(c, "Regador · memória", "regador-azul", 1000, 620, 380, t0 + 0.3, t0 + 1.6, pop=False)
    pega(c, r, t0 + 1.6)
    raios(c, "Pegou", 440, 640, 360, t0 + 1.65, t_comeco - 0.1, n=12)
    # No começo da partida: ainda não pegou (o regador de volta no lugar).
    figura_solta(c, "Regador · começo", "regador-azul", 1000, 620, 380, t_comeco + 0.1, t1)
    selo(c, "Ainda não", 1150, 470, t_ainda, t1, ok=False)
    salvar(c, "o-jogo-lembra")

    # A pergunta da Debinha (chegar na flor sem o regador), na coluna da direita e sem título; depois, a terceira:
    # sem o regador, a flor continua fechada e o aviso diz o que falta.
    c, t0, t1 = cena("Sem o regador", "o personagem chegar na flor", "o aviso diz o que falta.", recua=0.6)
    t_sem = p("sem o regador", t0)
    t_terceira = p("Essa é a terceira", t_sem)
    figura_solta(c, "Aventureiro · Debinha", "aventureiro", 1000, 470, 400, t0 + 0.1, t_terceira - 0.05)
    seta(c, "Até a flor", (1070, 650), (1110, 700), t0 + 0.4, t_terceira - 0.05)
    figura_solta(c, "Flor · Debinha", "flor-fechada", 1140, 850, 250, t0 + 0.6, t_terceira - 0.05)
    figura_solta(c, "Regador · Debinha", "regador-azul", 1200, 360, 150, t_sem - 0.1, t_terceira - 0.05)
    selo(c, "Sem o regador", 1250, 320, t_sem + 0.2, t_terceira - 0.05, ok=False, r=40)
    t0 = t_terceira
    t_fechada = p("a flor continua fechada", t0)
    t_aviso = p("e o aviso diz", t_fechada)
    titulo(c, [("3. Sem o ", False), ("regador", True)], t0 + 0.05, t1)
    painel2d(c, t0 + 0.05, t1)
    regador2d(c, t0 + 0.15, None, t1)
    flor2d(c, t0 + 0.15, None, t1)
    personagem2d(c, t0 + 0.2, t1, [(t0 + 0.3, *PERSONAGEM_2D[:2]), (t_fechada, *NA_FLOR)])
    aviso2d(c, [(t0 + 0.1, AVISO_INICIO), (t_aviso, AVISO_FALTA)], t1)
    fx, fy = centro(FLOR_2D, FLOR_2D[2], "flor")
    selo(c, "Fechada", fx + 100, fy - 60, t_fechada + 0.1, t1, ok=False)
    ax0, ay0 = tela(8, 8)
    ax1, ay1 = tela(952, 54)
    moldura(c, "Aviso", ax0, ay0, ax1, ay1, t_aviso + 0.05, t1, piscadas=2)
    salvar(c, "sem-o-regador")

    # 4. Com o regador: a flor abre e o aviso comemora.
    c, t0, t1 = cena("Com o regador", "Quarta: com o regador", "e o aviso comemora.")
    t_abre = p("a flor abre", t0)
    t_comemora = p("e o aviso comemora", t_abre)
    titulo(c, [("4. Com o ", False), ("regador", True)], t0 + 0.05, t1)
    painel2d(c, t0 + 0.05, t1)
    t_pega = t0 + 0.6
    t_aberta = max(t_abre, t_pega + 1.0)
    r = regador2d(c, t0 + 0.15, t_pega, t1)
    pega(c, r, t_pega)
    personagem2d(c, t0 + 0.2, t1, [(t0 + 0.2, 180, 80), (t_pega, *NO_REGADOR), (t_aberta, *NA_FLOR)])
    flor2d(c, t0 + 0.15, t_aberta, t1)
    aviso2d(c, [(t0 + 0.1, AVISO_INICIO), (t_pega, AVISO_PEGOU), (t_comemora, AVISO_ABRIU)], t1)
    fx, fy = centro(FLOR_2D, FLOR_2D[2], "flor")
    raios(c, "Abriu", fx, fy, 170, t_aberta + 0.1, t1)
    ax0, ay0 = tela(8, 8)
    ax1, ay1 = tela(952, 54)
    moldura(c, "Aviso", ax0, ay0, ax1, ay1, t_comemora + 0.05, t1, piscadas=2)
    salvar(c, "com-o-regador")

    c, t0, t1 = cena("Onde você aprendeu", "Você aprendeu tudo isso na Chave do Farol", "volte lá.")
    t_rec = p("a recolher e guardar a chave", t0)
    t_a2 = p("na Aula 2", t_rec)
    t_porta = p("a porta que confere a chave", t_a2)
    t_a3 = p("na Aula 3", t_porta)
    t_volte = p("volte lá", t_a3)
    # A fala diz a parte antes da aula ("a recolher e guardar a chave, na Aula 2"): a aula entra junto com a parte.
    del t_a2, t_a3
    onde_aprendeu(c, t0, t1, [(t_rec, "Aula 2", "acao"), (t_rec + 0.2, "Recolher e guardar a chave", "termo"),
                              (t_porta, "Aula 3", "acao"), (t_porta + 0.2, "A porta confere a chave", "termo")],
                  t_volte)
    salvar(c, "onde-aprendeu")


def a1p4():
    """Jardim A1P4: o regador indo para outro lugar ao alcance, os dois testes e onde
    você aprendeu (Chave do Farol, Aula 3)."""
    c, t0, t1 = cena("Outro lugar", "Nesta etapa, escolha outro lugar para o regador", "consiga chegar.")
    t_outro = p("escolha outro lugar", t0)
    t_chegar = p("o personagem consiga chegar", t_outro)
    titulo(c, [("Outro ", False), ("lugar", True)], t0 + 0.05, t_chegar - 0.05)
    titulo(c, [("Aonde ele ", False), ("chega", True)], t_chegar, t1)
    painel2d(c, t0 + 0.05, t1)
    flor2d(c, t0 + 0.15, None, t1)
    novo = (540, 430)
    t_muda0, t_muda1 = t_outro + 0.3, t_outro + 1.3
    t_pega = min(t_chegar + 1.2, t1 - 0.3)
    r = regador2d(c, t0 + 0.15, t_pega, t1)
    jc.caminho2d(c, r, [(t_muda0, *REGADOR_2D[:2]), (t_muda1, *novo)])
    pega(c, r, t_pega)
    a = centro(REGADOR_2D, REGADOR_2D[2], "regador")
    b = centro((novo[0], novo[1]), REGADOR_2D[2], "regador")
    trilha(c, "Lugar novo", a, ((a[0] + b[0]) / 2, a[1] - 40), b, t_muda0, t1, n=8)
    personagem2d(c, t0 + 0.2, t1, [(t_chegar, *PERSONAGEM_2D[:2]), (t_pega, novo[0] - 40, novo[1] - 110)])
    selo(c, "Chegou", b[0] + 90, b[1] - 70, t_pega + 0.05, t1)
    salvar(c, "outro-lugar")

    c, t0, t1 = cena("Os dois casos", "Depois teste de novo os dois casos", "a flor abre.")
    t_sem = p("sem o regador", t0)
    t_com = p("com ele", t_sem)
    titulo(c, [("Os dois ", False), ("casos", True)], t0 + 0.05, t1)
    # Os dois cartões entram logo, vazios: antes, a cena ficava 2,5 s só com o título (Jardim A1P4, 29/11/2026).
    cartao(c, "Sem o regador", 120, 340, 640, 960, t0 + 0.1, t1)
    figura_solta(c, "Regador · sem", "regador-azul", 250, 470, 140, t_sem, t1)
    selo(c, "Sem", 330, 420, t_sem + 0.2, t1, ok=False, r=40)
    figura_solta(c, "Flor fechada · sem", "flor-fechada", 400, 690, 220, t_sem + 0.1, t1)
    rotulo(c, "Fechada", "Fechada", 380, 880, t_sem + 0.4, t1, estilo="escuro")
    cartao(c, "Com o regador", 700, 340, 1220, 960, t0 + 0.25, t1)
    figura_solta(c, "Regador · com", "regador-azul", 830, 470, 140, t_com, t1)
    selo(c, "Com", 910, 420, t_com + 0.2, t1, r=40)
    figura_solta(c, "Flor aberta · com", "flor-aberta", 980, 690, 220, t_com + 0.1, t1)
    raios(c, "Abriu", 980, 700, 150, t_com + 0.4, t1)
    rotulo(c, "Aberta", "Aberta", 960, 880, t_com + 0.4, t1, estilo="reacao")
    salvar(c, "os-dois-casos")

    c, t0, t1 = cena("Onde você aprendeu", "Você aprendeu a mudar o lugar de um objeto", "volte lá.")
    t_aula = p("Aula 3", t0)
    t_parte = p("Escolha onde fica a chave", t_aula)
    t_volte = p("volte lá", t_parte)
    onde_aprendeu(c, t0, t1, [(t_aula, "Aula 3", "acao"), (t_parte, "Escolha onde fica a chave", "termo")], t_volte)
    salvar(c, "onde-aprendeu")


def a1p5():
    """Jardim A1P5: o jardim 2D pronto com a flor aberta (o roteiro pede), as três etapas feitas e a próxima aula
    em três dimensões."""
    c, t0, t1 = cena("Pronto", "Pronto, o seu jardim em duas dimensões", "a primeira parte da missão sozinho.")
    t_prog = p("está programado", t0)  # dito ainda embaixo da capa: vale o começo da cena
    t_voce = p("Você fez a primeira parte", t_prog)
    titulo(c, [("Seu jardim ", False), ("2D", True)], t0 + 0.05, t_prog - 0.05)
    titulo(c, [("Programado e ", False), ("enviado", True)], t_prog, t_voce - 0.05)
    titulo(c, [("Você fez ", False), ("sozinho", True)], t_voce, t1)
    painel2d(c, t0 + 0.05, t_voce - 0.05)
    t_abre = t0 + 0.6
    flor2d(c, t0 + 0.15, t_abre, t_voce - 0.05)
    personagem2d(c, t0 + 0.2, t_voce - 0.05, [(t0, *NA_FLOR)])
    aviso2d(c, [(t0 + 0.1, AVISO_ABRIU)], t_voce - 0.05)
    fx, fy = centro(FLOR_2D, FLOR_2D[2], "flor")
    raios(c, "Abriu", fx, fy, 170, t_abre + 0.1, t_voce - 0.05)
    selo(c, "Enviado", 1120, 900, t_prog + 0.6, t_voce - 0.05, r=56)
    etapas(c, 3, t_voce, t1, feitas=(1, 2, 3), t_feitas=t_voce + 0.7)
    salvar(c, "pronto")

    c, t0, t1 = cena("Próxima aula", "Na próxima aula", "em três dimensões.")
    t_prof = p("ganha profundidade", t0)
    t_tres = p("em três dimensões", t_prof)
    titulo(c, [("Na próxima ", False), ("aula", True)], t0 + 0.05, t_prof - 0.05)
    titulo(c, [("Três ", False), ("dimensões", True)], t_prof, t1)
    arte_do_curso(c, "curso-jardim", 150, 340, 1000, t0 + 0.1, t1)
    seta(c, "Profundidade", (420, 860), (700, 560), t_prof + 0.1, t1)
    rotulo(c, "3D", "3D", 1000, 880, t_tres, t1, estilo="acao", tam="g")
    salvar(c, "proxima-aula")


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5}
PARTES[(AULA, PARTE)]()
