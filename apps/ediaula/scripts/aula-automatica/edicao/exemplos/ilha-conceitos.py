"""Cenas de A Ilha do Farol no kit aprovado (29/11/2026), o molde da Chave do Farol: o fundo do curso (a ilha em
silhueta roxa que a Helena mandou, artes/fundo-ilha.png), título solto com marca-texto, cada coisa na palavra da
fala, o Zappy de verdade e o jogo 3D desenhado com os renders dos modelos do curso (ilha-render-modelos.py e
ilha-render-aula3.py: o aventureiro que anda, a pedra, a chave, o farol apagado e aceso, o barco) e o recorte do
jogo pronto (jogo-ilha.png). As artes de todas as aulas ficam juntas na pasta de blocos de cada parte.

Debinha: enquanto ela fala, grande à esquerda (até x ~900), a cena usa só a coluna da direita (x ~1100), sem título.

Uso: ilha-conceitos.py <aula> <parte> <base.edisvg> <pasta dos blocos> <pasta de saída (pecas da parte)>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edisvg_cena import AMARELO, BRANCO, NOITE, SUAVE, TINTA, VAIVEM, Cena, mao_toque, nid  # noqa: E402
from ilha_cena import Personagem, aperta, balao_pensa, camera, chao, no_chao, olho, tecla  # noqa: E402
from kit_cena import (  # noqa: E402
    anel,
    balao_fala,
    largura_comum,
    moldura,
    raios,
    rotulo,
    selo,
    seta,
    titulo,
)
from tempos_da_voz import Voz  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402

AULA, PARTE = int(sys.argv[1]), int(sys.argv[2])
BASE, BLOCOS, SAIDA = sys.argv[3:6]
voz = Voz.da_parte("ilha", AULA, PARTE)
fim_anterior = 0.0
numero = 0
FUNDO = "fundo-ilha"
# A capa cobre os primeiros 3 s; a cena começa no fim dela.
FIM_DA_CAPA = 3.0
# A coluna da direita, livre da Debinha e da faixa da apresentadora (x 1320).
COLUNA = 1100


def cena(nome, comeco, final, colar=False):
    """colar: a cena começa onde a anterior acaba (parte de experiência: nada da tela entre duas cenas)."""
    global fim_anterior
    t0, t1 = voz.trecho(comeco, final, depois=fim_anterior)
    t0 = max(t0, FIM_DA_CAPA)
    # Menos de 1,5 s de tela entre duas cenas, ou entre a capa e a primeira, vira uma piscada: a cena encosta.
    if fim_anterior and (colar or 0 < t0 - fim_anterior < 1.5):
        t0 = fim_anterior
    elif not fim_anterior and 0 < t0 - FIM_DA_CAPA < 1.5:
        t0 = FIM_DA_CAPA
    fim_anterior = t1
    return Cena(f"Conceito · {nome}", t0, t1, BASE, BLOCOS, SAIDA, fundo=FUNDO), t0, t1


def salvar(c, slug):
    global numero
    numero += 1
    c.salvar(f"conceito-{numero}-{slug}")


def p(frase, depois):
    return voz.palavra(frase, depois)


def figura_solta(c, nome, arq, cx, cy, lado, t0, t1, pop=True):
    """Um render solto na cena, centrado em (cx, cy), com `lado` px de largura."""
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


def jogo(c, x, y, largura, t0, t1, pop=True):
    """O recorte do jogo pronto (a ilha na vista do começo) num cartão branco."""
    _, w, _ = c.imagem("jogo-ilha")
    g, _ = c.bloco("jogo-ilha", x, y, largura / w, fundo=BRANCO, pad=10)
    c.mostra(g, t0, t1, pop=pop)
    return g


def sobe_e_some(c, g, t, dy=60):
    """A coisa pega: sobe, cresce um pouco e some (uma trilha por propriedade, então só para grupos sem pop)."""
    e = g["transform"]["sx"]
    gy = g["transform"]["y"]
    c.trilha(g, "y", [(t, gy, SUAVE), (t + 0.4, gy - dy, None)])
    for prop in ("sx", "sy"):
        c.trilha(g, prop, [(t, e, SUAVE), (t + 0.4, 1.4 * e, None)])


def setas_do_teclado(c, cx, cy, s, t0, t1, apertos=()):
    """As quatro setas do teclado juntas (cima em cima; esquerda, baixo e direita embaixo), como no teclado; a da
    direita afunda em cada aperto e ganha a moldura amarela. Uma seta sozinha num quadrado escuro parecia o botão de
    tocar um vídeo (Ilha A1P4, 29/11/2026)."""
    passo = 104 * s
    lugares = {"cima": (cx, cy - passo * 0.95), "esq": (cx - passo, cy), "baixo": (cx, cy), "dir": (cx + passo, cy)}
    teclas = {}
    for k, (nome, (x, y)) in enumerate(lugares.items()):
        g = tecla(c, f"Seta {nome}", x, y, seta=nome, s=s)
        c.mostra(g, t0 + 0.06 * k, t1)
        teclas[nome] = g
    if apertos:
        aperta(c, teclas["dir"], list(apertos), s=s)
        x, y = lugares["dir"]
        moldura(c, "Seta da direita", x - 60 * s, y - 56 * s, x + 60 * s, y + 56 * s, apertos[0] - 0.05, t1,
                piscadas=1)
    return teclas


# ── Aula 1 ─────────────────────────────────────────────────────────────────────────────────────────────────


def a1p1():
    """Ilha A1P1: a ilha em três dimensões e o desafio (achar a chave, acender o farol, o barco chegar), as setas ou
    W, A, S, D, a profundidade (perto e longe, o da frente esconde), a pergunta da Debinha e a tecla R."""
    # 1. A Ilha do Farol em três dimensões e o desafio de sempre.
    c, t0, t1 = cena("A Ilha do Farol", "Agora vamos levar essa ideia", "para o barco chegar.")
    t_ilha = p("A Ilha do Farol", t0)
    t_desafio = p("O desafio continua", t_ilha)
    t_chave = p("encontrar a chave", t_desafio)
    t_farol = p("acender o farol", t_chave)
    t_barco = p("para o barco chegar", t_farol)
    titulo(c, [("Em três ", False), ("dimensões", True)], t0 + 0.05, t_ilha - 0.05)
    titulo(c, [("A Ilha do ", False), ("Farol", True)], t_ilha, t_desafio - 0.05)
    titulo(c, [("O ", False), ("desafio", True)], t_desafio, t1)
    jogo(c, 130, 300, 1040, t0 + 0.1, t_chave - 0.05)
    # O desafio numa sequência: a chave, o farol que acende, o barco que chega.
    figura_solta(c, "Chave", "chave-dourada", 240, 640, 320, t_chave, t1)
    seta(c, "Chave para o farol", (410, 640), (520, 640), t_farol - 0.3, t1)
    apagado = figura_solta(c, "Farol apagado", "farol-listrado", 680, 620, 270, t_farol - 0.2, t_farol + 0.5,
                           pop=True)
    aceso = figura_solta(c, "Farol aceso", "farol-listrado-aceso", 680, 620, 270, t_farol + 0.4, t1, pop=False)
    raios(c, "Acendeu", 680, 430, 130, t_farol + 0.45, t1)
    seta(c, "Farol para o barco", (840, 640), (950, 640), t_barco - 0.3, t1)
    barco = figura_solta(c, "Barco", "barco-veleiro", 1100, 680, 340, t_barco, t1, pop=False)
    bx = barco["transform"]["x"]
    c.trilha(barco, "x", [(t_barco, bx + 60, SUAVE), (t_barco + 1.2, bx, None)])
    del apagado, aceso
    salvar(c, "a-ilha-do-farol")

    # 2. As setas ou as letras W, A, S e D.
    c, t0, t1 = cena("Setas ou W A S D", "As letras W, A, S e D", "também funcionam.")
    titulo(c, [("Setas ou ", False), ("W A S D", True)], t0 + 0.05, t1)
    s_ = 2.0
    setas = [("cima", 380, 480, "cima"), ("esquerda", 180, 670, "esq"), ("baixo", 380, 670, "baixo"),
             ("direita", 580, 670, "dir")]
    letras = [("W", 980, 480), ("A", 780, 670), ("S", 980, 670), ("D", 1180, 670)]
    for k, (nome, x, y, s) in enumerate(setas):
        g = tecla(c, f"Seta {nome}", x, y, seta=s, s=s_)
        c.mostra(g, t0 + 0.1 + 0.08 * k, t1)
    for k, (letra, x, y) in enumerate(letras):
        g = tecla(c, f"Letra {letra}", x, y, rotulo=letra, s=s_, cor="#3B2A6E")
        c.mostra(g, p("W, A, S e D", t0) + 0.15 * k, t1)
    rotulo(c, "Ou", "Ou", 680, 890, t0 + 0.4, t1, estilo="escuro")
    salvar(c, "setas-ou-wasd")

    # 3. A profundidade: perto e longe; o da frente esconde o de trás. Depois a pergunta da Debinha.
    c, t0, t1 = cena("A profundidade", "Essa é a novidade", "escondendo alguma coisa?")
    t_prof = p("a profundidade", t0)
    t_perto = p("mais perto", t_prof)
    t_longe = p("mais longe", t_perto)
    t_esconde = p("e o da frente pode esconder", t_longe)
    t_deb = p("Será que a pedra", t_esconde)
    titulo(c, [("A ", False), ("profundidade", True)], t0 + 0.05, t_esconde - 0.05)
    titulo(c, [("O da frente ", False), ("esconde", True)], t_esconde, t_deb - 0.05)
    # "a novidade de um jogo em três dimensões: a profundidade": o jogo, e a seta do fundo para a frente.
    jogo(c, 190, 330, 900, t0 + 0.1, t_perto - 0.1)
    seta(c, "Profundidade", (420, 860), (700, 520), t_prof + 0.1, t_perto - 0.1)
    chao(c, t_perto - 0.1, t_deb - 0.05)
    perto = no_chao(c, "Aventureiro · perto", "aventureiro-parado", 420, 990, 0.62)
    c.mostra(perto, t_perto, t_esconde - 0.05, pop=True)
    longe = no_chao(c, "Aventureiro · longe", "aventureiro-parado", 860, 560, 0.22)
    c.mostra(longe, t_longe, t_esconde - 0.05, pop=True)
    larg = largura_comum(c, ["Perto", "Longe"])
    rotulo(c, "Perto", "Perto", 420, 470, t_perto + 0.2, t_esconde - 0.05, estilo="termo", largura=larg)
    rotulo(c, "Longe", "Longe", 860, 360, t_longe + 0.2, t_esconde - 0.05, estilo="termo", largura=larg)
    # O aventureiro entra pelo fundo e passa atrás da pedra (ele vem antes da pedra na lista: fica atrás).
    tras = Personagem(c, "Aventureiro · atrás da pedra")
    tras.em(t_esconde, 260, 640, 0.36)
    tras.anda(t_esconde + 0.2, t_esconde + 1.4, (260, 640, 0.36), (660, 640, 0.36))
    tras.fechar()
    c.trilha(tras.g, "opacity", [(t_esconde - 0.01, 0, None), (t_esconde, 0, None), (t_esconde + 0.25, 100, None),
                                 (t_deb - 0.3, 100, None), (t_deb - 0.05, 0, None)])
    pedra = no_chao(c, "Pedra", "pedras", 660, 800, 0.8)
    c.mostra(pedra, t_esconde, t_deb - 0.05, pop=True)
    # A Debinha pergunta: a pedra na coluna da direita, com a dúvida em cima.
    pedra_d = no_chao(c, "Pedra · Debinha", "pedras", COLUNA, 820, 0.5)
    c.mostra(pedra_d, t_deb, t1, pop=True)
    rotulo(c, "Dúvida", "?", COLUNA, 420, t_deb + 0.4, t1, estilo="escuro", tam="g")
    salvar(c, "a-profundidade")

    # 4. Outra partida: a tecla R.
    c, t0, t1 = cena("Outra partida", "Para começar outra partida", "toque na tecla R.")
    t_r = p("tecla R", t0)
    titulo(c, [("Outra ", False), ("partida", True)], t0 + 0.05, t1)
    r = tecla(c, "Tecla R", 300, 620, rotulo="R", s=3.0, cor="#3B2A6E")
    c.mostra(r, t0 + 0.1, t1)
    aperta(c, r, [t_r + 0.05], s=3.0)
    seta(c, "Recomeça", (480, 620), (600, 620), t_r + 0.15, t1)
    jogo(c, 640, 400, 640, t0 + 0.3, t1)
    raios(c, "De novo", 960, 600, 240, t_r + 0.4, t1, n=14)
    salvar(c, "outra-partida")


def a1p2():
    """Ilha A1P2: o Passo a passo do projeto (a parte de cima da capa do caderno e o esquema dos blocos)."""
    c, t0, t1 = cena("Volte aqui", "Por isso, se você esquecer algum passo", "abrir o material.")
    t_volta = p("é só voltar aqui", t0)
    t_abrir = p("abrir o material", t_volta)
    titulo(c, [("Esqueceu um ", False), ("passo", True), ("?", False)], t0 + 0.05, t_volta - 0.05)
    titulo(c, [("Volte ao ", False), ("material", True)], t_volta, t1)
    zappy_vivo(c, "pensando", 110, 520, 300, t0 + 0.1, t1)
    capa, _ = c.bloco("capa-titulo", 560, 320, 1.0, fundo=BRANCO, pad=12)
    c.mostra(capa, t0 + 0.2, t_abrir + 0.35, pop=True)
    mao_toque(c, [(t_abrir, 560 + 306, 320 + 300)], t_volta + 0.4, t_abrir + 0.6)
    esquema, _ = c.bloco("esquema-blocos", 520, 420, 1.4, fundo=BRANCO, pad=16)
    c.mostra(esquema, t_abrir + 0.3, t1, pop=True)
    salvar(c, "volte-aqui")

    # A transcrição não ouve o "quiser" do fim (corta em "consultar onde").
    c, t0, t1 = cena("Guardar", "o material e consultar onde", "consultar onde")
    t_onde = p("onde", t0)
    titulo(c, [("Leia ", False), ("onde quiser", True)], t0 + 0.05, t1)
    capa, _ = c.bloco("capa-titulo", 200, 380, 0.8, fundo=BRANCO, pad=10)
    c.mostra(capa, t0 + 0.05, t1)
    seta(c, "Baixar", (900, 330), (900, 560), t0 + 0.1, t1)
    pasta = c.grupo("Pasta", 900, 760, [c.rect("degrau", -200, -84, 400, 220, "#D9A21E", rx=26),
                                         c.rect("aba", -180, -112, 150, 56, "#F2B33D", rx=16),
                                         c.rect("pasta", -200, -90, 400, 220, AMARELO, rx=26)], op=0)
    c.nos.append(pasta)
    c.mostra(pasta, t0 + 0.2, t1, pop=True)
    selo(c, "Guardado", 1060, 650, t_onde, t1)
    salvar(c, "guardar")


def a1p3():
    """Ilha A1P3, parte de experiência, toda em animação: a pedra esconde, depende de onde você olha, a câmera (os
    olhos do jogo), a pessoa que tapa a vista, a câmera que muda de lugar perto da chave escondida (a chave nunca
    aparece), a pergunta da Debinha, o convite e a investigação com o Zappy."""
    # 1. A pedra esconde o que está atrás; o que você vê depende de onde você olha.
    # "Lembra da pedra da ilha? No 3D, um objeto pode esconder" fica debaixo da capa: a cena abre no esconder.
    c, t0, t1 = cena("A pedra esconde", "Lembra da pedra da ilha", "depende de onde você olha.")
    t_esc = max(t0, p("um objeto pode esconder", 0))
    t_olha = p("o que você vê depende", t_esc)
    t_onde = p("de onde você olha", t_olha)
    titulo(c, [("A pedra ", False), ("esconde", True)], t0 + 0.05, t_olha - 0.05)
    titulo(c, [("Depende de onde ", False), ("olha", True)], t_olha, t1)
    chao(c, t0 + 0.05, t1)
    tras = Personagem(c, "Aventureiro · atrás da pedra")
    tras.em(t0, 260, 640, 0.36)
    tras.anda(t0 + 0.3, t0 + 1.5, (260, 640, 0.36), (650, 640, 0.36))
    # "de onde você olha": o olho vai para a direita; a pedra (perto) anda mais que o aventureiro (longe) e ele
    # aparece ao lado dela.
    tras.em(t_onde + 0.2, 650, 640, 0.36)
    tras.em(t_onde + 1.0, 780, 640, 0.36, SUAVE)
    tras.fechar()
    c.trilha(tras.g, "opacity", [(t0 + 0.2, 0, None), (t0 + 0.5, 100, None)])
    pedra = no_chao(c, "Pedra", "pedras", 650, 800, 0.8)
    c.mostra(pedra, t0 + 0.2, t1, pop=False)
    px, py = pedra["transform"]["x"], pedra["transform"]["y"]
    c.trilha(pedra, "x", [(t_onde + 0.2, px, None), (t_onde + 1.0, px - 260, SUAVE)])
    del py
    o = olho(c, "Olho", 330, 960)
    c.mostra(o, t_olha, t1, pop=True)
    c.trilha(o, "x", [(t_onde + 0.2, 330, None), (t_onde + 1.0, 1050, SUAVE)])
    salvar(c, "a-pedra-esconde")

    # 2. A câmera: de onde o jogo olha a ilha, como os seus olhos dentro do jogo.
    c, t0, t1 = cena("A câmera", "O lugar de onde o jogo olha", "dentro do jogo.", colar=True)
    t_nome = p("tem um nome", t0)
    t_olhos = p("como os seus olhos", t_nome)
    titulo(c, [("De onde o jogo ", False), ("olha", True)], t0 + 0.05, t_nome - 0.05)
    titulo(c, [("A ", False), ("câmera", True)], t_nome, t_olhos - 0.05)
    titulo(c, [("Os seus ", False), ("olhos", True)], t_olhos, t1)
    jogo(c, 520, 340, 760, t0 + 0.05, t1)
    cone = c.poly("O que a câmera vê", [(330, 600), (530, 345), (530, 820)], BRANCO)
    cone["transform"]["opacity"] = 0
    c.nos.append(cone)
    c.trilha(cone, "opacity", [(t0 + 0.6, 0, None), (t0 + 0.9, 30, None), (t1 - 0.3, 30, None), (t1, 0, None)])
    cam = camera(c, "Câmera", 260, 600)
    c.mostra(cam, t0 + 0.3, t_olhos, pop=True)
    rotulo(c, "Câmera", "câmera", 260, 790, t_nome + 0.2, t1, estilo="codigo")
    for k, dx in enumerate((-70, 70)):
        olhos = olho(c, f"Olhos · {k + 1}", 260 + dx, 600, s=0.8)
        c.mostra(olhos, t_olhos + 0.1 * k, t1, pop=True)
    salvar(c, "a-camera")

    # 3. A pessoa que tapa a vista: o aventureiro para na frente do Zappy; o Zappy muda de lugar e consegue olhar.
    c, t0, t1 = cena("Mude de lugar", "Sabe quando uma pessoa", "e consegue olhar.", colar=True)
    t_tapa = p("e tapa o que você quer ver", t0)
    t_muda = p("Você muda de lugar", t_tapa)
    t_olhar = p("e consegue olhar", t_muda)
    titulo(c, [("Alguém ", False), ("tapa", True), (" a vista", False)], t0 + 0.05, t_muda - 0.05)
    titulo(c, [("Mude de ", False), ("lugar", True)], t_muda, t1)
    zp, _ = zappy_vivo(c, "pensando", 520, 380, 300, t0 + 0.1, t_olhar)
    zx = zp["transform"]["x"]
    c.trilha(zp, "x", [(t_muda + 0.1, zx, SUAVE), (t_muda + 0.9, zx + 420, None)])
    pessoa = Personagem(c, "Aventureiro · na frente")
    pessoa.em(t0, 960, 915, 0.95)
    pessoa.anda(t0 + 0.4, t_tapa, (960, 915, 0.95), (630, 915, 0.95))
    pessoa.fechar()
    c.trilha(pessoa.g, "opacity", [(t0 + 0.2, 0, None), (t0 + 0.45, 100, None)])
    duvida = balao_pensa(c, "Balão · ?", 860, 330, "?")
    c.mostra(duvida, t_tapa + 0.3, t_muda, pop=True)
    viu, cabeca = zappy_vivo(c, "celebrando", 940, 380, 300, t_olhar, t1, pop=False)
    del viu, cabeca
    raios(c, "Viu", 1050, 530, 150, t_olhar + 0.1, t1)
    salvar(c, "mude-de-lugar")

    # 4. Na ilha, a câmera também muda de lugar; perto de uma pedra tem uma chave escondida (a chave não aparece).
    # A Debinha pergunta em seguida ("Se a câmera mudar de lugar, a chave também muda de lugar?"): a pedra e a
    # câmera passam para a coluna da direita, sem título.
    c, t0, t1 = cena("A câmera muda de lugar", "Na ilha, a câmera também pode mudar", "a chave também muda de lugar?",
                     colar=True)
    t_chave = p("tem uma chave escondida", t0)
    t_deb = p("Se a câmera mudar de lugar", t_chave)
    titulo(c, [("A câmera ", False), ("muda", True), (" de lugar", False)], t0 + 0.05, t_chave - 0.05)
    titulo(c, [("Uma chave ", False), ("escondida", True)], t_chave, t_deb - 0.05)
    chao(c, t0 + 0.05, t_deb - 0.05)
    pedra = no_chao(c, "Pedra", "pedras", 700, 820, 0.85)
    c.mostra(pedra, t0 + 0.1, t_deb - 0.05)
    cam = camera(c, "Câmera", 330, 760)
    c.mostra(cam, t0 + 0.3, t_deb - 0.05, pop=False)
    meio = (t0 + t_chave) / 2
    c.trilha(cam, "x", [(t0 + 0.8, 330, None), (meio - 0.3, 700, SUAVE), (meio + 0.6, 700, None),
                        (t_chave - 0.2, 1120, SUAVE)])
    c.trilha(cam, "y", [(t0 + 0.8, 760, None), (meio - 0.3, 380, SUAVE), (meio + 0.6, 380, None),
                        (t_chave - 0.2, 640, SUAVE)])
    rotulo(c, "Dúvida", "?", 700, 430, t_chave + 0.2, t_deb - 0.05, estilo="escuro", tam="g")
    anel(c, "A pedra", 700, 650, 230, t_chave + 0.1, t_deb - 0.05, pulsos=1)
    pedra_d = no_chao(c, "Pedra · Debinha", "pedras", COLUNA, 860, 0.5)
    c.mostra(pedra_d, t_deb, t1, pop=True)
    cam_d = camera(c, "Câmera · Debinha", COLUNA - 90, 470)
    c.mostra(cam_d, t_deb + 0.1, t1)
    c.trilha(cam_d, "x", [(t_deb + 0.4, COLUNA - 90, SUAVE), (t_deb + 1.4, COLUNA + 90, None)])
    rotulo(c, "Dúvida · Debinha", "?", COLUNA, 650, t_deb + 1.0, t1, estilo="escuro", tam="g")
    salvar(c, "a-camera-muda-de-lugar")

    # 6. O que você acha? Você vai testar.
    c, t0, t1 = cena("Você vai testar", "O que você acha", "testar na experiência.", colar=True)
    t_testar = p("Isso você vai testar", t0)
    titulo(c, [("O que você ", False), ("acha", True), ("?", False)], t0 + 0.05, t_testar - 0.05)
    titulo(c, [("Você vai ", False), ("testar", True)], t_testar, t1)
    zappy_vivo(c, "pensando", 300, 400, 380, t0 + 0.05, t1)
    duvida = balao_pensa(c, "Balão · ?", 640, 360, "?")
    c.mostra(duvida, t0 + 0.5, t_testar - 0.05, pop=True)
    pedra = no_chao(c, "Pedra", "pedras", 950, 860, 0.5)
    c.mostra(pedra, t_testar, t1, pop=True)
    lupa = c.grupo("Lupa", 1010, 560, [c.rect("cabo", 40, 52, 30, 110, "#6B4A2B", rx=14),
                                        c.rect("aro", -70, -70, 140, 140, "none", rx=70, stroke=BRANCO, sw=18),
                                        c.rect("vidro", -58, -58, 116, 116, "#CFE8FF", rx=58, op=45)], op=0)
    lupa["children"][0]["transform"]["rotation"] = -30
    c.nos.append(lupa)
    c.mostra(lupa, t_testar + 0.3, t1, pop=True)
    # A lupa passeia pela pedra (a investigação começando).
    c.trilha(lupa, "x", [(t_testar + 0.8, 1010, SUAVE), (t_testar + 2.0, 860, SUAVE), (t_testar + 3.2, 1040, None)])
    salvar(c, "voce-vai-testar")

    # 7. A investigação: o que muda e o que fica, de lugares diferentes; o Zappy mostra; repita quando quiser.
    c, t0, t1 = cena("Investigar", "Agora você vai investigar", "repetir quando quiser.", colar=True)
    t_igual = p("e o que continua no mesmo lugar", t0)
    t_lugares = p("de lugares diferentes", t_igual)
    t_zappy = p("vai te mostrando", t_lugares)  # o "Zappy" sai "zap" na transcrição
    t_repete = p("e você pode repetir", t_zappy)
    titulo(c, [("Sua ", False), ("investigação", True)], t0 + 0.05, t_zappy - 0.05)
    titulo(c, [("O Zappy ", False), ("mostra", True)], t_zappy, t1)
    pedra = no_chao(c, "Pedra", "pedras", 560, 760, 0.6)
    c.mostra(pedra, t0 + 0.1, t_zappy - 0.05)
    larg = largura_comum(c, ["Muda?", "Fica?"])
    rotulo(c, "Muda", "Muda?", 1080, 470, t0 + 0.5, t_zappy - 0.05, estilo="acao", largura=larg)
    rotulo(c, "Fica", "Fica?", 1080, 610, t_igual + 0.2, t_zappy - 0.05, estilo="reacao", largura=larg)
    for k, (x, y) in enumerate(((240, 760), (560, 380), (880, 640))):
        cam = camera(c, f"Câmera {k + 1}", x, y)
        c.mostra(cam, t_lugares + 0.25 * k, t_zappy - 0.05, pop=True)
    _, cabeca = zappy_vivo(c, "falando", 160, 450, 420, t_zappy, t1, falas=[(t_zappy + 0.2, t_repete - 0.1)])
    balao_fala(c, "Testa", "Vamos testar?", cabeca, t_zappy + 0.3, t1, tam=46, maxw=380)
    rotulo(c, "Repita", "De novo!", 980, 820, t_repete + 0.2, t1, estilo="acao")
    raios(c, "Repita", 980, 820, 190, t_repete + 0.3, t1)
    salvar(c, "investigar")


def a1p4():
    """Ilha A1P4: o jogo ainda não sabe, câmera e personagem, os quadros, onde vai o bloco (com a pergunta da
    Debinha), o bloco que faz andar e a velocidade, andando e parado, você programou, a próxima aula."""
    # 1. A seta ainda não faz nada: o jogo ainda não sabe.
    c, t0, t1 = cena("Ainda não sabe", "porque o jogo ainda não sabe", "faz ele andar.")
    titulo(c, [("O jogo ainda não ", False), ("sabe", True)], t0 + 0.05, t1)
    setas_do_teclado(c, 400, 700, 1.7, t0 + 0.05, t1, apertos=(t0 + 0.5, t0 + 1.3, t0 + 2.1))
    parado = no_chao(c, "Aventureiro parado", "aventureiro-parado", 860, 900, 0.62)
    c.mostra(parado, t0 + 0.1, t1, pop=True)
    rotulo(c, "Dúvida", "?", 860, 370, t0 + 0.6, t1, estilo="escuro", tam="g")
    salvar(c, "ainda-nao-sabe")

    # 2. Na experiência quem mudava de lugar era a câmera; agora é o personagem.
    c, t0, t1 = cena("Quem sai do lugar", "Na experiência, quem mudava de lugar", "é o personagem!")
    t_agora = p("Agora quem vai sair do lugar", t0)
    titulo(c, [("Antes, a ", False), ("câmera", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora, o ", False), ("personagem", True)], t_agora, t1)
    chao(c, t0 + 0.05, t1)
    cam = camera(c, "Câmera", 380, 520)
    c.mostra(cam, t0 + 0.1, t_agora - 0.05, pop=False)
    c.trilha(cam, "x", [(t0 + 0.5, 380, SUAVE), (t_agora - 0.4, 900, None)])
    andando = Personagem(c, "Aventureiro andando")
    andando.em(t_agora, 300, 960, 0.55)
    andando.anda(t_agora + 0.2, t1 - 0.2, (300, 960, 0.55), (980, 960, 0.55))
    andando.fechar()
    c.trilha(andando.g, "opacity", [(t_agora - 0.01, 0, None), (t_agora, 0, None), (t_agora + 0.25, 100, None)])
    selo(c, "Agora", 1150, 640, t_agora + 0.4, t1)
    salvar(c, "quem-sai-do-lugar")

    # 3. Os quadros: o jogo desenha a cena muitas vezes por segundo; em todo quadro, olha as setas.
    c, t0, t1 = cena("Os quadros", "Lembra dos quadros do jogo 2D", "as setas em todo o quadro.")
    t_desenha = p("O jogo desenha a cena", t0)
    t_igual = p("No 3D é igual", t_desenha)
    t_setas = p("o jogo precisa olhar as setas", t_igual)
    titulo(c, [("Lembra dos ", False), ("quadros", True), ("?", False)], t0 + 0.05, t_igual - 0.05)
    titulo(c, [("No 3D é ", False), ("igual", True)], t_igual, t_setas - 0.05)
    titulo(c, [("Olha as ", False), ("setas", True)], t_setas, t1)
    for i in range(4):
        x = 110 + 290 * i
        ta = t_desenha + 0.5 * i
        g = c.grupo(f"Quadro {i + 1}", x, 380, [c.rect("degrau", 0, 10, 260, 380, "#B9C6D9", rx=28),
                                                  c.rect("folha", 0, 0, 260, 380, BRANCO, rx=28),
                                                  c.rect("chão", 20, 300, 220, 14, "#DCE6F2", rx=7)], op=0)
        c.nos.append(g)
        c.mostra(g, ta, t1, pop=True)
        quadro = "aventureiro-parado" if i == 0 else f"aventureiro-andando-{1 + (i - 1) % 4}"
        a = no_chao(c, f"Quadro {i + 1} · aventureiro", quadro, x + 70 + 30 * i, 690, 0.36)
        c.mostra(a, ta + 0.1, t1)
        olho_ = olho(c, f"Quadro {i + 1} · olho", x + 70, 440, s=0.45)
        c.mostra(olho_, t_setas + 0.3 * i, t1, pop=True)
        k = tecla(c, f"Quadro {i + 1} · seta", x + 190, 440, seta="dir", s=0.6)
        c.mostra(k, t_setas + 0.3 * i + 0.1, t1, pop=True)
    selo(c, "Igual", 1180, 560, t_igual + 0.2, t_setas - 0.05)
    salvar(c, "os-quadros")

    # 4. A Debinha pergunta onde vai o bloco; a resposta: dentro de A cada quadro da cena, na área Enquanto estiver
    # rodando (o bloco de verdade, recortado da gravação).
    c, t0, t1 = cena("Onde vai o bloco", "E onde eu coloco o bloco", "Enquanto estiver rodando.")
    t_dentro = p("Dentro do bloco A cada quadro", t0)
    t_area = p("na área Enquanto estiver rodando", t_dentro)
    _, w, _ = c.imagem("bloco-andar")
    bloco, _ = c.bloco("bloco-andar", COLUNA - 190, 760, 380 / w, fundo=BRANCO, pad=14)
    c.mostra(bloco, t0 + 0.1, t_dentro - 0.05, pop=True)
    rotulo(c, "Dúvida", "?", COLUNA, 560, t0 + 0.5, t_dentro - 0.05, estilo="escuro", tam="g")
    titulo(c, [("Onde vai o ", False), ("bloco", True), ("?", False)], t_dentro, t1)
    _, w, _ = c.imagem("area-rodando")
    s_ = 1100 / w
    area, _ = c.bloco("area-rodando", 140, 400, s_, pad=18)
    c.mostra(area, t_dentro, t1, pop=True)
    # O bloco A cada quadro da cena (x 20 a 315, y 60 a 130) e o cabeçalho da área (x 0 a 461, y 4 a 62), medidos
    # no recorte de 752 x 202.
    moldura(c, "A cada quadro", 140 + 16 * s_, 400 + 56 * s_, 140 + 319 * s_, 400 + 134 * s_, t_dentro + 0.3,
            t_area - 0.05)
    moldura(c, "Enquanto estiver rodando", 140 - 4 * s_, 400, 140 + 465 * s_, 400 + 66 * s_, t_area + 0.1, t1)
    salvar(c, "onde-vai-o-bloco")

    # 5. O bloco que faz andar: olha a seta e leva o personagem; o nome e a velocidade.
    c, t0, t1 = cena("Faz andar", "em todo o quadro, ele olha qual seta", "mais rápido o personagem anda.")
    t_leva = p("e leva o personagem", t0)
    t_nome = p("O nome no bloco", t_leva)
    t_num = p("E o número é a velocidade", t_nome)
    t_maior = p("quanto maior", t_num)
    titulo(c, [("Olha a ", False), ("seta", True)], t0 + 0.05, t_nome - 0.05)
    titulo(c, [("O ", False), ("personagem", True)], t_nome, t_num - 0.05)
    titulo(c, [("A ", False), ("velocidade", True)], t_num, t1)
    _, w, _ = c.imagem("bloco-andar")
    s_ = 1100 / w
    bloco, _ = c.bloco("bloco-andar", 140, 330, s_, pad=16)
    c.mostra(bloco, t0 + 0.05, t1, pop=True)
    # Os campos no recorte de 678 x 74: "personagem" de x 77 a 209 (y 14 a 63), a velocidade de x 603 a 655.
    moldura(c, "Nome", 140 + 72 * s_, 330 + 9 * s_, 140 + 214 * s_, 330 + 68 * s_, t_nome + 0.2, t_num - 0.05)
    moldura(c, "Velocidade", 140 + 598 * s_, 330 + 9 * s_, 140 + 660 * s_, 330 + 68 * s_, t_num + 0.2, t1)
    setas_do_teclado(c, 290, 780, 1.1, t0 + 0.3, t_nome - 0.05, apertos=(t_leva - 0.2,))
    anda = Personagem(c, "Aventureiro andando")
    anda.em(t0, 520, 960, 0.45)
    anda.anda(t_leva, t_leva + 1.6, (520, 960, 0.45), (1000, 960, 0.45))
    anda.fechar()
    c.trilha(anda.g, "opacity", [(t0 + 0.4, 0, None), (t0 + 0.65, 100, None), (t_nome - 0.3, 100, None),
                                 (t_nome - 0.05, 0, None)])
    nome = no_chao(c, "Personagem · nome", "aventureiro-parado", 660, 960, 0.45)
    c.mostra(nome, t_nome + 0.3, t_num - 0.05, pop=True)
    # Quanto maior, mais rápido: o de cima (3) anda menos que o de baixo (4) no mesmo tempo.
    for i, (vel, y, dist) in enumerate(((3, 690, 300), (4, 990, 600))):
        a = Personagem(c, f"Velocidade {vel}")
        a.em(t_maior, 330, y, 0.42)
        a.anda(t_maior + 0.2, t_maior + 1.8, (330, y, 0.42), (330 + dist, y, 0.42))
        a.fechar()
        c.trilha(a.g, "opacity", [(t_num + 0.2, 0, None), (t_num + 0.45, 100, None)])
        rotulo(c, f"Número {vel}", str(vel), 170, y - 110, t_num + 0.3 + 0.2 * i, t1, estilo="codigo")
    salvar(c, "faz-andar")

    # 6. Andando, ele mexe as pernas e os braços; parado, ele respira.
    c, t0, t1 = cena("Andando e parado", "Andando, ele mexe", "Parado, ele respira.")
    t_parado = p("Parado, ele respira", t0)
    titulo(c, [("Andando", True), (" e ", False), ("parado", True)], t0 + 0.05, t1)
    andando = Personagem(c, "Andando")
    andando.em(t0, 380, 940, 0.6)
    andando.anda(t0 + 0.2, t1, (380, 940, 0.6), (380, 940, 0.6), passo=0.16)
    andando.fechar()
    c.trilha(andando.g, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None)])
    parado = no_chao(c, "Parado", "aventureiro-parado", 940, 940, 0.6, op=0)
    e = parado["transform"]["sy"]
    gy = parado["transform"]["y"]
    c.trilha(parado, "opacity", [(t_parado - 0.01, 0, None), (t_parado, 0, None), (t_parado + 0.25, 100, None)])
    respira = [(t_parado, e, SUAVE)]
    t = t_parado
    while t + 1.2 < t1:
        respira += [(t + 0.6, e * 1.03, SUAVE), (t + 1.2, e, SUAVE)]
        t += 1.2
    c.trilha(parado, "sy", respira)
    c.trilha(parado, "y", [(k_[0], gy - 640 * (k_[1] - e), k_[2]) for k_ in respira])
    larg = largura_comum(c, ["Andando", "Parado"])
    rotulo(c, "Andando", "Andando", 380, 420, t0 + 0.3, t1, estilo="acao", largura=larg)
    rotulo(c, "Parado", "Parado", 940, 420, t_parado + 0.2, t1, estilo="reacao", largura=larg)
    salvar(c, "andando-e-parado")

    # 7. Você programou o movimento: ele anda pela ilha em três dimensões.
    c, t0, t1 = cena("Você programou", "Pronto, você programou", "em três dimensões!")
    t_anda = p("agora ele anda pela ilha", t0)
    titulo(c, [("Você ", False), ("programou", True), ("!", False)], t0 + 0.05, t1)
    chao(c, t0 + 0.05, t1)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 260, 980, 0.5)
    a.anda(t_anda, t1 - 0.2, (260, 980, 0.5), (560, 560, 0.24))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None)])
    _, cabeca = zappy_vivo(c, "celebrando", 820, 420, 360, t0 + 0.3, t1)
    raios(c, "Programou", 1000, 600, 230, t0 + 0.5, t1, n=14)
    del cabeca
    salvar(c, "voce-programou")

    # 8. Na próxima aula: um lugar para a chave e o personagem pegando a chave.
    c, t0, t1 = cena("Na próxima aula", "Na próxima aula", "a pegar a chave.")
    t_lugar = p("escolher um lugar para a chave", t0)
    t_pegar = p("a pegar a chave", t_lugar)
    titulo(c, [("Na próxima ", False), ("aula", True)], t0 + 0.05, t1)
    # Sem o chão de areia: a chave dourada sumia nele (contraste abaixo de 1,5).
    chave = no_chao(c, "Chave", "chave-dourada", 980, 900, 0.55)
    c.trilha(chave, "opacity", [(t_lugar - 0.01, 0, None), (t_lugar, 0, None), (t_lugar + 0.3, 100, None),
                                (t_pegar + 0.6, 100, None), (t_pegar + 0.9, 0, None)])
    sobe_e_some(c, chave, t_pegar + 0.5)
    anel(c, "Lugar da chave", 980, 790, 170, t_lugar + 0.2, t_pegar, pulsos=2)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 300, 950, 0.72)
    a.anda(t_pegar - 0.9, t_pegar + 0.4, (300, 950, 0.72), (820, 930, 0.7))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None)])
    raios(c, "Pegou", 980, 760, 160, t_pegar + 0.5, t1)
    salvar(c, "na-proxima-aula")


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4}
PARTES[(AULA, PARTE)]()
