"""Cenas de O Jardim Secreto no kit aprovado (29/11/2026), o molde da Ilha do Farol: o fundo do curso (o jardim em
silhueta coral que a Helena mandou, artes/fundo-jardim.png), título solto com marca-texto, cada coisa na palavra da
fala, o Zappy de verdade e o jogo 2D desenhado com as artes do jogo (jardim_cena: o painel, o aventureiro, o regador,
a flor fechada e a aberta, o aviso do alto do jogo) na Aula 1, e o jardim 3D na Aula 2 (o chão de grama em
perspectiva e os renders de jardim-render-modelos.py: o aventureiro que anda, o regador, a flor fechada e a
aberta). Substitui as cenas de jardim-conceitos.py (24/11). A capa do Passo a passo (A2P5, capa-caderno) é a primeira
página do caderno do Jardim (passo-a-passo-do-projeto.pdf no sistema-zero).

A missão do Faísca não monta blocos no vídeo (memória "Missão do posto"): as cenas mostram o que o jogo precisa
fazer e em que aula da Chave do Farol a criança aprendeu, sem dica e sem quiz. No fim (Parte 5), as três etapas
aparecem como três cartões com figuras (andar; o regador e a flor; um lugar novo), todas com o selo de feita. A frase
que abre as Partes 2 a 4 ("Primeira etapa...") fica embaixo da capa: ali não tem cena.

Debinha e Dedé (Partes 1 e 3 de cada aula): enquanto falam, grande à esquerda (até x ~900), a cena usa só a coluna da direita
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
CHAVE, ILHA = "curso-chave-do-farol", "curso-ilha-do-farol"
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
    """As quatro setas no canto de baixo do jogo 2D, em cruz como no jogo pronto."""
    cx, cy = tela(480, 525)
    return setas_em_cruz(c, cx, cy, t0, t1, seguros)


def setas_em_cruz(c, cx, cy, t0, t1, seguros=(), s=0.8):
    """As quatro setas em cruz (cima em cima; esquerda, baixo e direita embaixo), com a de baixo em (cx, cy).
    seguros = [(seta, de, até), ...]: a seta afunda enquanto está segura e ganha a moldura amarela."""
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


def onde_aprendeu(c, t0, t1, itens, t_volte, arte=CHAVE, t_curso=None):
    """A arte da capa do curso base (a Chave do Farol na Aula 1, a Ilha do Farol na Aula 2) e, ao lado, as pílulas da aula e das partes, cada uma na sua palavra.
    itens = [(tempo, texto, estilo), ...]. No "volte lá", a seta volta para a capa."""
    titulo(c, [("Você já ", False), ("aprendeu", True)], t0 + 0.05, t_volte - 0.05)
    titulo(c, [("Volte ", False), ("lá", True)], t_volte, t1)
    arte_do_curso(c, arte, 110, 380, 520, t0 + 0.1, t1)
    # No nome do curso, o selo na capa: sem ele, a cena ficava mais de 4 s parada antes da primeira pílula.
    if t_curso is not None:
        selo(c, "Este curso", 620, 400, t_curso, t1)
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


# ── Aula 2 (o jardim em 3D) ────────────────────────────────────────────────────────────────────────────────
# O chão de grama em perspectiva e os renders (jardim-render-modelos.py), em (px, py, s) com os pés no lugar.
P3, R3, F3 = jc.P3, jc.R3, jc.F3
# O chão de grama escura, como na Ilha: no verde claro do jardim_cena, o regador azul e a flor rosa sumiam
# (contraste abaixo de 1,5 em 64% e 73% deles).
jc.GRAMA, jc.GRAMA_BORDA = "#3E8E5A", "#2F7347"
# Onde o aventureiro pára: encostando no regador (na frente dele) e na frente da flor.
NO_R3, NA_F3 = (560, 740, 0.42), (860, 880, 0.5)
AVISO3D = (132, 322, 1268, 414)


def missao_3d(c, t0, t1, t_pegar, t_chegar):
    """O jogo 3D pronto: o aventureiro pega o regador (que some) e chega na flor, que floresce."""
    jc.chao3d(c, t0 + 0.05, t1)
    t_pega = t_pegar + 0.8
    t_chegar = max(t_chegar, t_pega + 0.1)
    t_abre = max(t_chegar + 0.5, min(t_chegar + 0.9, t1 - 0.5))
    r = jc.regador3d(c, t0 + 0.15, t_pega, t1)
    pega(c, r, t_pega)
    jc.flor3d(c, t0 + 0.2, t_abre, t1)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t_pegar, t_pega, P3, NO_R3), (t_chegar, t_abre, NO_R3, NA_F3)])
    raios(c, "Abriu", F3[0], 690, 170, t_abre + 0.1, t1)
    return t_abre


def a2p1():
    """Jardim A2P1: o título sobre o jogo (2D na Aula 1, agora 3D), a mesma missão no 3D, a pergunta do Dedé, a
    tecla R, quem programa é você e onde você aprendeu (Ilha do Farol)."""
    # 1. O título O Jardim Secreto sobre o jogo (o roteiro pede): a tela plana da Aula 1 e o jardim em 3D.
    c, t0, t1 = cena("O Jardim Secreto", "Na Aula 1", "em três dimensões!")
    t_duas = p("em duas dimensões", t0)
    t_agora = p("Agora o jardim ganhou", t_duas)
    t_tres = p("em três dimensões", t_agora)
    titulo(c, [("O Jardim ", False), ("Secreto", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Em três ", False), ("dimensões", True)], t_agora, t1)
    painel2d(c, t0 + 0.05, t_agora - 0.05)
    regador2d(c, t0 + 0.15, None, t_agora - 0.05)
    flor2d(c, t0 + 0.15, None, t_agora - 0.05)
    personagem2d(c, t0 + 0.2, t_agora - 0.05, [(t0, *PERSONAGEM_2D[:2])])
    rotulo(c, "2D", "2D", 660, 900, t_duas, t_agora - 0.05, estilo="acao", tam="g")
    arte_do_curso(c, "curso-jardim", 150, 340, 1000, t_agora, t1)
    seta(c, "Profundidade", (420, 860), (700, 560), t_agora + 0.4, t1)
    rotulo(c, "3D", "3D", 1000, 880, t_tres, t1, estilo="acao", tam="g")
    salvar(c, "o-jardim-secreto")

    # 2. A missão continua a mesma: pegar o regador e chegar na flor, agora pelo chão.
    c, t0, t1 = cena("A missão", "A missão continua a mesma", "para ela abrir.")
    t_pegar = p("pegar o regador", t0)
    t_chegar = p("chegar até a flor", t_pegar)
    titulo(c, [("A mesma ", False), ("missão", True)], t0 + 0.05, t_pegar - 0.05)
    titulo(c, [("Pegue o ", False), ("regador", True)], t_pegar, t_chegar - 0.05)
    titulo(c, [("Chegue na ", False), ("flor", True)], t_chegar, t1)
    missao_3d(c, t0, t1, t_pegar, t_chegar)
    salvar(c, "a-missao")

    # 3. A pergunta do Dedé (o regador está no mesmo lugar do 2D?), na coluna da direita e sem título; depois, isso
    # a criança descobre jogando, e outra partida é a tecla R.
    c, t0, t1 = cena("Será?", "o regador está no mesmo lugar", "toque na tecla R.", recua=0.6)
    t_deixo = p("Isso eu deixo", t0)
    t_outra = p("Para começar outra partida", t_deixo)
    t_r = p("tecla R", t_outra)
    figura_solta(c, "Regador 2D · Dedé", "regador-azul", 990, 480, 210, t0 + 0.1, t_deixo - 0.05)
    seta(c, "Para o 3D", (1060, 590), (1110, 650), t0 + 0.6, t_deixo - 0.05)
    figura_solta(c, "Regador 3D · Dedé", "regador-3d", 1140, 790, 320, t0 + 0.9, t_deixo - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 400, t0 + 1.2, t_deixo - 0.05, estilo="escuro", tam="g")
    t0 = t_deixo
    titulo(c, [("Descubra ", False), ("jogando", True)], t0 + 0.05, t_outra - 0.05)
    titulo(c, [("Outra ", False), ("partida", True)], t_outra, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    jc.regador3d(c, t0 + 0.15, None, t1)
    jc.flor3d(c, t0 + 0.15, None, t1)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t0, NA_F3), (t_r + 0.15, t_r + 0.9, NA_F3, P3)])
    zappy_vivo(c, "pensando", 1040, 400, 200, t0 + 0.2, t_outra - 0.05)
    r = tecla(c, "Tecla R", 1160, 940, rotulo="R", s=1.8, cor="#7A2E2A")
    c.mostra(r, t_outra + 0.1, t1)
    aperta(c, r, [t_r + 0.05], s=1.8)
    moldura(c, "Tecla R", 1160 - 100, 940 - 94, 1160 + 100, 940 + 94, t_r - 0.05, t1, piscadas=1)
    salvar(c, "outra-partida")

    # 4. Como na Aula 1, quem programa é você; em cada parte, eu mostro e você programa.
    c, t0, t1 = cena("Quem programa", "Como na Aula 1", "você programa no Estúdio.")
    t_quem = p("quem programa é você", t0)
    t_cada = p("Em cada parte", t_quem)
    t_mostro = p("eu mostro", t_cada)
    t_voce = p("e você programa", t_mostro)
    titulo(c, [("Como na ", False), ("Aula 1", True)], t0 + 0.05, t_quem - 0.05)
    titulo(c, [("Quem programa é ", False), ("você", True)], t_quem, t_cada - 0.05)
    titulo(c, [("Em cada ", False), ("parte", True)], t_cada, t1)
    zappy_vivo(c, "falando", 150, 400, 330, t0 + 0.1, t_cada - 0.05)
    figura_solta(c, "Você", "menina-de-laco", 920, 560, 480, t_quem, t_cada - 0.05)
    rotulo(c, "Você programa", "Você programa", 920, 830, t_quem + 0.2, t_cada - 0.05, estilo="acao")
    arte_do_curso(c, "curso-jardim", 130, 420, 480, t_cada + 0.1, t1)
    rotulo(c, "Eu mostro", "Eu mostro", 370, 770, t_mostro + 0.15, t1, estilo="termo")
    seta(c, "Depois você", (650, 560), (760, 560), t_voce - 0.2, t1)
    figura_solta(c, "Você · Estúdio", "menina-de-laco", 1000, 560, 440, t_voce, t1)
    rotulo(c, "Você programa · 2", "Você programa", 1000, 800, t_voce + 0.15, t1, estilo="acao")
    salvar(c, "quem-programa")

    # 5. Tudo o que precisa, aprendeu na Ilha do Farol; a aula de cada coisa; é só voltar lá.
    c, t0, t1 = cena("Você já sabe", "Tudo o que você precisa", "é só voltar lá.")
    t_ilha = p("Ilha do Farol", t0)
    t_digo = p("eu digo em qual aula", t_ilha)
    t_voltar = p("é só voltar lá", t_digo)
    titulo(c, [("Você já ", False), ("sabe", True)], t0 + 0.05, t_digo - 0.05)
    titulo(c, [("Em qual ", False), ("aula", True)], t_digo, t_voltar - 0.05)
    titulo(c, [("É só ", False), ("voltar lá", True)], t_voltar, t1)
    arte_do_curso(c, ILHA, 110, 380, 560, t0 + 0.1, t1)
    selo(c, "Já aprendeu", 640, 400, t_ilha + 0.1, t1)
    larg = largura_comum(c, ["Aula 1", "Aula 2", "Aula 3"])
    for k in range(3):
        rotulo(c, f"Aula {k + 1}", f"Aula {k + 1}", 1000, 450 + 150 * k, t_digo + 0.2 + 0.25 * k, t1, estilo="acao",
               largura=larg)
    moldura(c, "Uma aula", 1000 - larg / 2 - 16, 600 - 62, 1000 + larg / 2 + 16, 600 + 62, t_digo + 1.0, t1,
            piscadas=2)
    seta(c, "Voltar lá", (860, 600), (720, 600), t_voltar + 0.1, t1)
    salvar(c, "voce-ja-sabe")


def a2p2():
    """Jardim A2P2: andar pelo chão (segura e anda para cada lado, solta e para), recolher o regador e onde você
    aprendeu (Ilha do Farol, Aulas 1 e 2)."""
    c, t0, t1 = cena("Andar pelo chão", "Nesta etapa, o seu jogo precisa fazer duas coisas", "quando solta, ele para.")
    t_prim = p("Primeira", t0)
    t_quando = p("quando você segura uma seta", t_prim)
    t_solta = p("e quando solta", t_quando)
    titulo(c, [("Duas ", False), ("coisas", True)], t0 + 0.05, t_prim - 0.05)
    titulo(c, [("1. Andar pelo ", False), ("chão", True)], t_prim, t_solta - 0.05)
    titulo(c, [("Solta e ", False), ("para", True)], t_solta, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    jc.regador3d(c, t0 + 0.15, None, t1)
    jc.flor3d(c, t0 + 0.15, None, t1)
    # Para a direita, para o fundo (cima) e para a esquerda, cada seta segura no seu trecho; ao soltar, ele para.
    a = t_quando + 0.3
    d = max(0.6, (t_solta - a - 0.3) / 3)
    pontos = [P3, (800, 980, 0.5), (800, 760, 0.42), (430, 760, 0.42)]
    caminho, seguros = [], []
    for k, nome in enumerate(("dir", "cima", "esq")):
        ta = a + k * (d + 0.15)
        caminho.append((ta, ta + d, pontos[k], pontos[k + 1]))
        seguros.append((nome, ta, ta + d))
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, caminho)
    setas_em_cruz(c, 1185, 495, t_prim + 0.2, t1, seguros, s=0.75)
    salvar(c, "andar-pelo-chao")

    c, t0, t1 = cena("Recolher o regador", "Segunda: quando o personagem encosta no regador",
                     "um aviso conta que ele pegou.")
    t_some = p("o regador some", t0)
    t_aviso = p("e um aviso conta", t_some)
    titulo(c, [("2. Recolher o ", False), ("regador", True)], t0 + 0.05, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    jc.flor3d(c, t0 + 0.15, None, t1)
    r = jc.regador3d(c, t0 + 0.15, t_some + 0.1, t1)
    pega(c, r, t_some + 0.1)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(min(t0 + 0.4, t_some - 0.6), t_some, P3, NO_R3)])
    jc.aviso3d(c, [(t0 + 0.1, AVISO_INICIO), (t_aviso, AVISO_PEGOU)], t1)
    moldura(c, "Aviso", *AVISO3D, t_aviso + 0.05, t1, piscadas=2)
    salvar(c, "recolher-o-regador")

    c, t0, t1 = cena("Onde você aprendeu", "Você já sabe fazer as duas coisas", "volte lá.")
    t_ilha = p("Ilha do Farol", t0)
    t_a1 = p("Aula 1", t_ilha)
    t_p1 = p("Faça o personagem andar", t_a1)
    t_a2 = p("na Aula 2", t_p1)
    t_p2 = p("Recolha a chave", t_a2)
    t_volte = p("volte lá", t_p2)
    onde_aprendeu(c, t0, t1, [(t_a1, "Aula 1", "acao"), (t_p1, "Faça o personagem andar", "termo"),
                              (t_a2, "Aula 2", "acao"), (t_p2, "Recolha a chave", "termo")], t_volte, arte=ILHA,
                  t_curso=t_ilha)
    salvar(c, "onde-aprendeu")


def a2p3():
    """Jardim A2P3: as quatro coisas (o jogo lembra, sem o regador, com o regador, abre uma vez só), a pergunta do
    Dedé e onde você aprendeu (Ilha do Farol, Aulas 2 e 3)."""
    # 1. Quatro coisas; a primeira: o jogo lembra (não, vira sim quando o regador some; no começo, não).
    c, t0, t1 = cena("O jogo lembra", "Nesta etapa, o seu jogo precisa fazer quatro coisas", "ele ainda não pegou.")
    t_prim = p("Primeira", t0)
    t_comeco = p("No começo da partida", t_prim)
    t_ainda = p("ainda não pegou", t_comeco)
    titulo(c, [("Quatro ", False), ("coisas", True)], t0 + 0.05, t_prim - 0.05)
    titulo(c, [("1. O jogo ", False), ("lembra", True)], t_prim, t_comeco - 0.05)
    titulo(c, [("No ", False), ("começo", True)], t_comeco, t1)
    larg = largura_comum(c, ["1", "2", "3", "4"], tam="g", estilo="acao")
    for k in range(4):
        rotulo(c, f"Coisa {k + 1}", str(k + 1), 300 + 220 * k, 640, t0 + 0.3 + 0.25 * k, t_prim - 0.05,
               estilo="acao", tam="g", largura=larg)
    variavel(c, "Código · temRegador", "temRegador", 440, 640, [], w=640, t0=t_prim + 0.1, t1=t1, cor_nome=TINTA)
    t_sim = t_prim + 1.5
    valores = [(t_prim + 0.35, "não"), (t_sim, "sim"), (t_comeco + 0.1, "não")]
    for k, (t, texto) in enumerate(valores):
        fim = valores[k + 1][0] if k + 1 < len(valores) else t1 - 0.12
        v = c.texto(f"Código · temRegador · valor {k + 1}", texto, 440, 662, 64, TINTA, ancora="middle", op=0)
        c.nos.append(v)
        c.mostra(v, t, fim, pop=True)
    r = figura_solta(c, "Regador · memória", "regador-3d", 1000, 640, 420, t_prim + 0.2, t_sim, pop=False)
    pega(c, r, t_sim)
    raios(c, "Pegou", 440, 640, 360, t_sim + 0.05, t_comeco - 0.1, n=12)
    figura_solta(c, "Regador · começo", "regador-3d", 1000, 640, 420, t_comeco + 0.1, t1)
    selo(c, "Ainda não", 1170, 520, t_ainda, t1, ok=False)
    salvar(c, "o-jogo-lembra")

    # 2. Sem o regador: a flor continua fechada e o aviso diz o que falta.
    c, t0, t1 = cena("Sem o regador", "Segunda: sem o regador", "o aviso diz o que falta.")
    t_fechada = p("a flor continua fechada", t0)
    t_aviso = p("e o aviso diz", t_fechada)
    titulo(c, [("2. Sem o ", False), ("regador", True)], t0 + 0.05, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    jc.regador3d(c, t0 + 0.15, None, t1)
    jc.flor3d(c, t0 + 0.15, None, t1)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t0 + 0.3, max(t_fechada, t0 + 1.3), P3, NA_F3)])
    jc.aviso3d(c, [(t0 + 0.1, AVISO_INICIO), (t_aviso, AVISO_FALTA)], t1)
    selo(c, "Fechada", 1130, 560, t_fechada + 0.1, t1, ok=False)
    moldura(c, "Aviso", *AVISO3D, t_aviso + 0.05, t1, piscadas=2)
    salvar(c, "sem-o-regador")

    # 3. Com o regador: a flor floresce e o aviso comemora.
    c, t0, t1 = cena("Com o regador", "Terceira: com o regador", "e o aviso comemora.")
    t_floresce = p("a flor floresce", t0)
    t_comemora = p("e o aviso comemora", t_floresce)
    titulo(c, [("3. Com o ", False), ("regador", True)], t0 + 0.05, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    t_pega = t0 + 0.6
    t_aberta = max(t_floresce, t_pega + 1.0)
    r = jc.regador3d(c, t0 + 0.15, t_pega, t1)
    pega(c, r, t_pega)
    jc.flor3d(c, t0 + 0.15, t_aberta, t1)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t0 + 0.2, t_pega, (470, 800, 0.44), NO_R3),
                                                     (t_pega + 0.05, t_aberta, NO_R3, NA_F3)])
    jc.aviso3d(c, [(t0 + 0.1, AVISO_INICIO), (t_pega, AVISO_PEGOU), (t_comemora, AVISO_ABRIU)], t1)
    raios(c, "Abriu", F3[0], 690, 170, t_aberta + 0.1, t1)
    moldura(c, "Aviso", *AVISO3D, t_comemora + 0.05, t1, piscadas=2)
    salvar(c, "com-o-regador")

    # 4. A pergunta do Dedé (voltar na flor depois que ela abriu), na coluna da direita e sem título; depois, a
    # quarta: a flor continua aberta e não floresce de novo.
    c, t0, t1 = cena("Uma vez só", "o personagem voltar na flor", "Ela abre uma vez só.", recua=0.6)
    t_abriu = p("depois que ela abriu", t0)
    t_quarta = p("Essa é a quarta", t_abriu)
    t_continua = p("a flor continua aberta", t_quarta)
    t_uma = p("Ela abre uma vez só", t_continua)
    figura_solta(c, "Aventureiro · Dedé", "aventureiro-parado", 990, 520, 260, t0 + 0.1, t_quarta - 0.05)
    seta(c, "Volta", (1050, 700), (1100, 740), t0 + 0.5, t_quarta - 0.05)
    figura_solta(c, "Flor aberta · Dedé", "flor-3d-aberta", 1160, 800, 300, t0 + 0.3, t_quarta - 0.05)
    rotulo(c, "Dúvida", "?", 1190, 460, t_abriu, t_quarta - 0.05, estilo="escuro", tam="g")
    t0 = t_quarta
    titulo(c, [("4. Continua ", False), ("aberta", True)], t0 + 0.05, t_uma - 0.05)
    titulo(c, [("Abre uma ", False), ("vez só", True)], t_uma, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    aberta = jc.no_chao(c, "Flor aberta", "flor-3d-aberta", *F3)
    jc.vis(c, aberta, [(t0 + 0.1, t1)])
    t_volta = max(t_continua, t0 + 2.2)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t0 + 0.2, t0 + 1.1, NA_F3, (450, 960, 0.5)),
                                                     (t0 + 1.3, t_volta, (450, 960, 0.5), NA_F3)])
    selo(c, "Continua aberta", 1130, 560, t_volta + 0.05, t1)
    salvar(c, "uma-vez-so")

    c, t0, t1 = cena("Onde você aprendeu", "Você aprendeu tudo isso na Ilha do Farol", "volte lá.")
    t_guardar = p("que pegou a chave", t0) - 0.5  # a transcrição junta "aguardar"
    t_farol = p("o farol que confere a chave", t_guardar)
    t_acende = p("e acende uma vez só", t_farol)
    t_volte = p("volte lá", t_acende)
    onde_aprendeu(c, t0, t1, [(t_guardar, "Aula 2", "acao"), (t_guardar + 0.2, "Guardar que pegou a chave", "termo"),
                              (t_farol, "Aula 3", "acao"), (t_acende, "Acende uma vez só", "termo")], t_volte,
                  arte=ILHA, t_curso=p("Ilha do Farol", t0))
    salvar(c, "onde-aprendeu")


def a2p4():
    """Jardim A2P4: o regador indo para outro lugar do chão ao alcance, os dois testes e onde você aprendeu (Ilha
    do Farol, Aula 3)."""
    from ilha_cena import percurso
    c, t0, t1 = cena("Outro lugar", "Nesta etapa, escolha outro lugar no chão", "consiga chegar.")
    t_outro = p("escolha outro lugar", t0)
    t_chegar = p("o personagem consiga chegar", t_outro)
    titulo(c, [("Outro ", False), ("lugar", True)], t0 + 0.05, t_chegar - 0.05)
    titulo(c, [("Aonde ele ", False), ("chega", True)], t_chegar, t1)
    jc.chao3d(c, t0 + 0.05, t1)
    jc.flor3d(c, t0 + 0.15, None, t1)
    novo = (700, 870, 0.4)
    t_muda0, t_muda1 = t_outro + 0.3, t_outro + 1.3
    t_pega = max(t_muda1 + 1.0, min(t_chegar + 1.2, t1 - 0.3))
    r = jc.regador3d(c, t0 + 0.15, t_pega, t1)
    # Uma trilha por propriedade: a mudança de lugar e o "pegou" (cresce enquanto some) no mesmo percurso.
    percurso(c, r, "regador-3d", [(t_muda0, R3, None), (t_muda1, novo, SUAVE), (t_pega - 0.3, novo, SUAVE),
                                  (t_pega, (novo[0], novo[1], novo[2] * 1.35), None)])
    trilha(c, "Lugar novo", (R3[0], R3[1] - 70), (R3[0] + 120, R3[1] + 20), (novo[0], novo[1] - 70), t_muda0, t1, n=8)
    jc.personagem3d(c, "Aventureiro", t0 + 0.2, t1, [(t_chegar, t_pega, P3, (630, 910, 0.46))])
    selo(c, "Chegou", novo[0] + 110, novo[1] - 160, t_pega + 0.05, t1)
    salvar(c, "outro-lugar")

    c, t0, t1 = cena("Os dois casos", "Depois teste de novo os dois casos", "a flor floresce.")
    t_sem = p("sem o regador", t0)
    t_com = p("com ele", t_sem)
    titulo(c, [("Os dois ", False), ("casos", True)], t0 + 0.05, t1)
    cartao(c, "Sem o regador", 120, 340, 640, 960, t0 + 0.1, t1)
    cartao(c, "Com o regador", 700, 340, 1220, 960, t0 + 0.25, t1)
    figura_solta(c, "Regador · sem", "regador-3d", 250, 460, 200, t_sem, t1)
    selo(c, "Sem", 340, 420, t_sem + 0.2, t1, ok=False, r=40)
    figura_solta(c, "Flor fechada · sem", "flor-3d-fechada", 400, 680, 300, t_sem + 0.1, t1)
    rotulo(c, "Fechada", "Fechada", 380, 900, t_sem + 0.4, t1, estilo="escuro")
    figura_solta(c, "Regador · com", "regador-3d", 830, 460, 200, t_com, t1)
    selo(c, "Com", 920, 420, t_com + 0.2, t1, r=40)
    figura_solta(c, "Flor aberta · com", "flor-3d-aberta", 980, 680, 300, t_com + 0.1, t1)
    raios(c, "Floresceu", 980, 660, 160, t_com + 0.4, t1)
    rotulo(c, "Aberta", "Aberta", 960, 900, t_com + 0.4, t1, estilo="reacao")
    salvar(c, "os-dois-casos")

    c, t0, t1 = cena("Onde você aprendeu", "Você aprendeu a mudar o lugar de um objeto", "volte lá.")
    t_ilha = p("Ilha do Farol", t0)
    t_aula = p("Aula 3", t_ilha)
    t_parte = p("Escolha seu esconderijo", t_aula)
    t_volte = p("volte lá", t_parte)
    onde_aprendeu(c, t0, t1, [(t_aula, "Aula 3", "acao"), (t_parte, "Escolha seu esconderijo e teste de verdade",
                                                            "termo")], t_volte, arte=ILHA, t_curso=t_ilha)
    salvar(c, "onde-aprendeu")


def a2p5():
    """Jardim A2P5: missão cumprida (o jardim 3D com a flor aberta, o roteiro pede), as duas aulas feitas e a capa
    do Passo a passo do projeto (no fim da Aula 1)."""
    c, t0, t1 = cena("Missão cumprida", "Missão cumprida", "está completa.")
    t_com = p("Com as duas aulas", t0)
    t_completa = p("está completa", t_com)
    titulo(c, [("Missão ", False), ("cumprida!", True)], t0 + 0.05, t_com - 0.05)
    titulo(c, [("Missão ", False), ("completa", True)], t_com, t1)
    jc.chao3d(c, t0 + 0.05, t_com - 0.05)
    jc.flor3d(c, t0 + 0.1, t0 + 0.5, t_com - 0.05)
    jc.personagem3d(c, "Aventureiro", t0 + 0.15, t_com - 0.05, [(t0, NA_F3)])
    raios(c, "Abriu", F3[0], 690, 170, t0 + 0.6, t_com - 0.05)
    # As duas aulas: o jardim 2D e o 3D, cada um com o selo.
    arte_do_curso(c, "jardim-acolhedor", 120, 400, 520, t_com, t1)
    arte_do_curso(c, "curso-jardim", 700, 400, 520, t_com + 0.2, t1)
    rotulo(c, "2D", "2D", 380, 800, t_com + 0.3, t1, estilo="acao", tam="g")
    rotulo(c, "3D", "3D", 960, 800, t_com + 0.45, t1, estilo="acao", tam="g")
    selo(c, "Aula 1 feita", 620, 420, t_completa, t1)
    selo(c, "Aula 2 feita", 1200, 420, t_completa + 0.2, t1)
    salvar(c, "missao-cumprida")

    c, t0, t1 = cena("Passo a passo", "Se quiser conferir", "no fim da Aula 1.")
    t_passo = p("o Passo a passo do projeto", t0)
    t_fim = p("no fim da Aula 1", t_passo)
    titulo(c, [("Passo a passo do ", False), ("projeto", True)], t0 + 0.05, t_fim - 0.05)
    titulo(c, [("No fim da ", False), ("Aula 1", True)], t_fim, t1)
    _, w, _ = c.imagem("capa-caderno")
    capa, _ = c.bloco("capa-caderno", 200, 320, 440 / w, fundo=jc.BRANCO, pad=12)
    c.mostra(capa, t0 + 0.1, t1, pop=True)
    zappy_vivo(c, "pensando", 820, 520, 300, t0 + 0.3, t_fim - 0.05)
    moldura(c, "Passo a passo", 188, 308, 664, 958, t_passo, t_fim + 0.6, piscadas=2)
    rotulo(c, "Aula 1", "Aula 1", 960, 600, t_fim, t1, estilo="acao", tam="g")
    seta(c, "Fim da Aula 1", (820, 600), (700, 600), t_fim + 0.2, t1)
    salvar(c, "passo-a-passo")


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5,
          (2, 1): a2p1, (2, 2): a2p2, (2, 3): a2p3, (2, 4): a2p4, (2, 5): a2p5}
PARTES[(AULA, PARTE)]()
