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
from ilha_cena import Personagem, aperta, balao_pensa, camera, chao, mao, no_chao, olho, tecla, variavel  # noqa: E402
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
    trilha,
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


# ── Aula 2 ─────────────────────────────────────────────────────────────────────────────────────────────────


def chao_grama(c, t0, t1=None):
    """O chão em perspectiva, de grama escura: a chave dourada sumia no chão de areia (contraste abaixo de 1,5)."""
    return chao(c, t0, t1, cor="#3E8E5A", borda="#2F7347")


def caixa_var(c, nome, rot, cx, cy, valores, t0, t1, w=400):
    """A variável desenhada (aba laranja com o nome, o valor dentro). valores = [(t, texto), ...]; o último sai um
    pouco antes da caixa, para não sobrar texto sem a caixa atrás no último quadro."""
    # O nome e os valores (temChave, falso, verdadeiro) são do código: os nós vão como "Código", que pode começar
    # com minúscula.
    g = variavel(c, f"Código · {nome}", rot, cx, cy, [], w=w, t0=t0, t1=t1, cor_nome=TINTA)
    for k, (t, texto) in enumerate(valores):
        fim = valores[k + 1][0] if k + 1 < len(valores) else t1 - 0.12
        v = c.texto(f"Código · {nome} · valor {k + 1}", texto, cx, cy + 22, 60, TINTA, ancora="middle", op=0)
        c.nos.append(v)
        c.mostra(v, t, fim, pop=True)
    return g


def tela_2d(c, x, y, w, h, t0, t1):
    """A tela do jogo 2D: um cartão claro, plano (sem profundidade)."""
    # Azul-escuro: a chave dourada sumia num cartão claro (contraste abaixo de 1,5).
    g = c.grupo("Tela 2D", x, y, [c.rect("degrau", 0, 10, w, h, "#183A5E", rx=24),
                                   c.rect("tela", 0, 0, w, h, "#24507E", rx=24, stroke=BRANCO, sw=6)], op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def eixos(c, ox, oy, t_x, t_y, t_z, t1, comp=300):
    """Os três sentidos a partir de (ox, oy): x para o lado, y para cima, z para a frente (na diagonal, como a
    profundidade), cada um com o seu rótulo de código, na palavra dele."""
    for nome, t, fim, (lx, ly) in (("x", t_x, (ox + comp, oy), (ox + comp + 50, oy)),
                                  ("y", t_y, (ox, oy - comp), (ox, oy - comp - 60)),
                                  ("z", t_z, (ox - comp * 0.62, oy + comp * 0.62),
                                   (ox - comp * 0.62 - 50, oy + comp * 0.62 + 30))):
        seta(c, f"Sentido {nome}", (ox, oy), fim, t, t1)
        rotulo(c, f"Eixo {nome}", nome, lx, ly, t + 0.25, t1, estilo="codigo")


def palmas(c, cx, cy, t0, t1, t_toca, s=1.0):
    """As duas mãos se aproximando; em t_toca elas se tocam e sai o "Plá!" com os raios."""
    esq = mao(c, "Mão esquerda", cx - 220 * s, cy, s=s)
    dir_ = mao(c, "Mão direita", cx + 220 * s, cy, espelho=True, s=s)
    for g, sinal in ((esq, -1), (dir_, 1)):
        c.mostra(g, t0, t1)
        x0 = g["transform"]["x"]
        c.trilha(g, "x", [(t0 + 0.3, x0, SUAVE), (t_toca - 0.5, cx + sinal * 120 * s, SUAVE),
                         (t_toca - 0.2, cx + sinal * 150 * s, SUAVE), (t_toca, cx + sinal * 62 * s, None),
                         (t_toca + 0.25, cx + sinal * 100 * s, SUAVE)])
    raios(c, "Plá", cx, cy - 60 * s, 170 * s, t_toca, t1, n=14)
    rotulo(c, "Plá", "Plá!", cx, max(330, cy - 330 * s), t_toca + 0.05, t1, estilo="acao", tam="g")


def convite(c, t0, t1, t_testar, figura):
    """O que você acha? Você vai testar: o Zappy pensando, a dúvida e, no testar, a figura da experiência."""
    titulo(c, [("O que você ", False), ("acha", True), ("?", False)], t0 + 0.05, t_testar - 0.05)
    titulo(c, [("Você vai ", False), ("testar", True)], t_testar, t1)
    zappy_vivo(c, "pensando", 300, 400, 380, t0 + 0.05, t1)
    duvida = balao_pensa(c, "Balão · ?", 640, 360, "?")
    c.mostra(duvida, t0 + 0.4, t_testar - 0.05, pop=True)
    figura(t_testar)


def zappy_mostra(c, t_zappy, t_repete, t1):
    """O Zappy mostra o que testar, e "De novo!" no repetir."""
    _, cabeca = zappy_vivo(c, "falando", 160, 450, 420, t_zappy, t1, falas=[(t_zappy + 0.2, t_repete - 0.1)])
    balao_fala(c, "Testa", "Vamos testar?", cabeca, t_zappy + 0.3, t1, tam=46, maxw=380)
    rotulo(c, "Repita", "De novo!", 980, 820, t_repete + 0.2, t1, estilo="acao")
    raios(c, "Repita", 980, 820, 190, t_repete + 0.3, t1)


def a2p1():
    """Ilha A2P1, parte de experiência, toda em animação: um lugar novo para a chave, o x e o y do jogo 2D, os três
    números do 3D, a estante de livros (lados, perto e longe, mais alto), os números da chave, a pergunta do Dedé
    sobre o y, o convite e a investigação com o Zappy."""
    # 1. A chave vai ganhar um lugar novo; no 2D, dois números escolhiam o lugar na tela.
    c, t0, t1 = cena("Um lugar novo", "Seu personagem já anda", "um lugar na tela.")
    t_2d = p("No jogo 2D", 0)
    t_x = p("x e y", t_2d)
    titulo(c, [("Um lugar ", False), ("novo", True)], t0 + 0.05, t_2d - 0.05)
    titulo(c, [("No jogo ", False), ("2D", True)], t_2d, t1)
    chao_grama(c, t0 + 0.05, t_2d - 0.05)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 300, 900, 0.5)
    a.anda(t0 + 0.2, t_2d - 0.3, (300, 900, 0.5), (520, 700, 0.4))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None), (t_2d - 0.3, 100, None),
                              (t_2d - 0.05, 0, None)])
    chave = no_chao(c, "Chave · lugar novo", "chave-dourada", 900, 760, 0.5)
    c.mostra(chave, t0 + 0.4, t_2d - 0.05, pop=True)
    raios(c, "Lugar novo", 900, 650, 150, t0 + 0.6, t_2d - 0.05)
    tela_2d(c, 160, 330, 1000, 620, t_2d, t1)
    chave2d = no_chao(c, "Chave · 2D", "chave-dourada", 760, 640, 0.4)
    c.mostra(chave2d, t_2d + 0.2, t1, pop=True)
    seta(c, "x no 2D", (240, 880), (720, 880), t_x, t1)
    rotulo(c, "x no 2D", "x", 480, 820, t_x + 0.2, t1, estilo="codigo")
    seta(c, "y no 2D", (240, 880), (240, 520), t_x + 0.5, t1)
    rotulo(c, "y no 2D", "y", 320, 620, t_x + 0.7, t1, estilo="codigo")
    salvar(c, "um-lugar-novo")

    # 2. No 3D, três números: x, y e z.
    c, t0, t1 = cena("Três números", "No 3D, o mundo tem profundidade", "três números x y e z.", colar=True)
    t_tres = p("três números", t0)
    t_xx = p("x y e z", t_tres)
    titulo(c, [("A ", False), ("profundidade", True)], t0 + 0.05, t_tres - 0.05)
    titulo(c, [("Três ", False), ("números", True)], t_tres, t1)
    chao_grama(c, t0 + 0.05, t1)
    fundo = Personagem(c, "Aventureiro · profundidade")
    fundo.em(t0, 420, 980, 0.5)
    fundo.anda(t0 + 0.4, t_tres - 0.3, (420, 980, 0.5), (560, 560, 0.22))
    fundo.fechar()
    c.trilha(fundo.g, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None), (t_tres - 0.3, 100, None),
                                  (t_tres - 0.05, 0, None)])
    chave = no_chao(c, "Chave", "chave-dourada", 700, 700, 0.4)
    c.mostra(chave, t0 + 0.2, t1, pop=True)
    eixos(c, 700, 700, t_xx, t_xx + 0.45, t_xx + 0.9, t1, comp=260)
    salvar(c, "tres-numeros")

    # 3. A estante de livros: andar para os lados, chegar mais perto ou mais longe, olhar mais alto.
    c, t0, t1 = cena("A estante", "Imagine procurar um livro", "jeitos diferentes de mudar de lugar.", colar=True)
    t_lados = p("andar para os lados", t0)
    t_perto = p("chegar mais perto", t_lados)
    t_alto = p("numa prateleira mais alta", t_perto)
    t_tres = p("São três jeitos", t_alto)
    titulo(c, [("Uma ", False), ("estante", True)], t0 + 0.05, t_tres - 0.05)
    titulo(c, [("Três ", False), ("jeitos", True)], t_tres, t1)
    cores = ["#E85D75", "#3AA0FF", "#FFC02E", "#2EB872", "#8E6CEF", "#FF8A3D"]
    filhos = [c.rect("móvel", 0, 0, 760, 600, "#8B5A33", rx=18)]
    for k in range(3):
        y = 40 + 190 * k
        filhos.append(c.rect(f"fundo {k + 1}", 24, y, 712, 150, "#5E3B20", rx=8))
        x = 40
        for j in range(9):
            w = 54 + (j * 7) % 22
            h = 110 + (j * 13 + k * 7) % 34
            filhos.append(c.rect(f"livro {k + 1}.{j + 1}", x, y + 150 - h, w, h, cores[(j + k) % 6], rx=6))
            x += w + 10
    estante = c.grupo("Estante", 180, 330, filhos, op=0)
    c.nos.append(estante)
    c.mostra(estante, t0 + 0.1, t1, pop=True)
    zp, _ = zappy_vivo(c, "pensando", 260, 640, 260, t0 + 0.3, t1, pop=False)
    zx, zy, zs = zp["transform"]["x"], zp["transform"]["y"], zp["transform"]["sx"]
    c.trilha(zp, "x", [(t_lados, zx, SUAVE), (t_lados + 1.0, zx + 420, SUAVE)])
    for prop in ("sx", "sy"):
        c.trilha(zp, prop, [(t_perto, zs, SUAVE), (t_perto + 0.8, zs * 1.35, SUAVE), (t_perto + 1.6, zs * 0.8, SUAVE),
                            (t_alto - 0.1, zs, SUAVE)])
    c.trilha(zp, "y", [(t_alto, zy, SUAVE), (t_alto + 0.9, zy - 230, None)])
    larg = largura_comum(c, ["Lados", "Perto e longe", "Mais alto"])
    for k, texto in enumerate(("Lados", "Perto e longe", "Mais alto")):
        rotulo(c, f"Jeito {k + 1}", texto, 1120, 470 + 170 * k, t_tres + 0.25 * k, t1, estilo="termo", largura=larg)
    salvar(c, "a-estante")

    # 4. Os três números da chave, cada um muda o lugar de um jeito; o Dedé pergunta sobre o y.
    c, t0, t1 = cena("Os números da chave", "Na ilha, a chave também tem", "fazia no jogo 2D?", colar=True)
    t_cada = p("e cada um muda o lugar", t0)
    t_dede = p("e o y será que continua", t_cada)
    titulo(c, [("Os números da ", False), ("chave", True)], t0 + 0.05, t_dede - 0.05)
    chave = no_chao(c, "Chave", "chave-dourada", 640, 640, 0.6)
    c.mostra(chave, t0 + 0.1, t_dede - 0.05, pop=True)
    larg = largura_comum(c, ["x", "y", "z"], estilo="codigo")
    for k, letra in enumerate("xyz"):
        x = 330 + 310 * k
        rotulo(c, f"Número {letra}", letra, x, 820, t0 + 0.4 + 0.25 * k, t_dede - 0.05, estilo="codigo", largura=larg)
        rotulo(c, f"Dúvida {letra}", "?", x, 940, t_cada + 0.2 * k, t_dede - 0.05, estilo="escuro")
    # O Dedé, grande à esquerda: o y e a dúvida na coluna da direita.
    rotulo(c, "y · Dedé", "y", COLUNA, 520, t_dede + 0.1, t1, estilo="codigo", tam="g")
    rotulo(c, "Dúvida · Dedé", "?", COLUNA, 700, t_dede + 0.5, t1, estilo="escuro", tam="g")
    salvar(c, "os-numeros-da-chave")

    # 5. O que você acha? Você vai testar.
    c, t0, t1 = cena("Você vai testar", "O que você acha", "testar na experiência.", colar=True)

    def chave_e_numeros(t):
        chave = no_chao(c, "Chave", "chave-dourada", 980, 860, 0.45)
        c.mostra(chave, t, t1, pop=True)
        for k, letra in enumerate("xyz"):
            rotulo(c, f"Teste {letra}", letra, 780 + 200 * k, 470, t + 0.3 + 0.2 * k, t1, estilo="codigo")

    convite(c, t0, t1, p("Isso você vai testar", t0), chave_e_numeros)
    salvar(c, "voce-vai-testar")

    # 6. A investigação: cada número aumenta e diminui; o Zappy mostra; repita quando quiser.
    c, t0, t1 = cena("Investigar", "Agora você vai investigar", "repetir quando quiser.", colar=True)
    t_aum = p("aumenta", t0)
    t_dim = p("diminui", t_aum)
    t_zappy = p("vai te mostrando", t_dim)  # o "Zappy" sai "zap" na transcrição
    t_repete = p("e você pode repetir", t_zappy)
    titulo(c, [("Para onde a chave ", False), ("vai", True), ("?", False)], t0 + 0.05, t_zappy - 0.05)
    titulo(c, [("O Zappy ", False), ("mostra", True)], t_zappy, t1)
    chave = no_chao(c, "Chave", "chave-dourada", 330, 760, 0.5)
    c.mostra(chave, t0 + 0.1, t_zappy - 0.05, pop=True)
    kx, ky = chave["transform"]["x"], chave["transform"]["y"]
    c.trilha(chave, "x", [(t0 + 0.6, kx, SUAVE), (t0 + 1.4, kx + 90, SUAVE), (t0 + 2.2, kx - 70, SUAVE),
                         (t0 + 3.0, kx, SUAVE)])
    c.trilha(chave, "y", [(t0 + 2.2, ky, SUAVE), (t0 + 2.8, ky - 90, SUAVE), (t0 + 3.4, ky, SUAVE)])
    larg = largura_comum(c, ["Aumenta", "Diminui"], tam="p")
    for k, letra in enumerate("xyz"):
        y = 420 + 190 * k
        rotulo(c, f"Número {letra}", letra, 640, y, t0 + 0.3 + 0.2 * k, t_zappy - 0.05, estilo="codigo")
        rotulo(c, f"Aumenta {letra}", "Aumenta", 880, y - 40, t_aum + 0.15 * k, t_zappy - 0.05, estilo="acao",
               tam="p", largura=larg)
        rotulo(c, f"Diminui {letra}", "Diminui", 880, y + 50, t_dim + 0.15 * k, t_zappy - 0.05, estilo="reacao",
               tam="p", largura=larg)
    zappy_mostra(c, t_zappy, t_repete, t1)
    salvar(c, "investigar")


def a2p2():
    """Ilha A2P2: o que a experiência mostrou (x e z pelo chão, y na altura; no 2D o y era na tela), o lugar novo
    da chave e a área Ao iniciar, os três números do bloco Colocar o objeto chave, a mesma altura (só o x mudou) e
    a reação que vem depois (as palmas da experiência do contato)."""
    # 1. O que você descobriu.
    c, t0, t1 = cena("O que você descobriu", "Lembra da experiência", "o lugar na tela.")
    t_xz = max(t0, p("o x e o z levavam", 0))
    t_y = p("e o y mudava a altura", t_xz)
    t_2d = p("No jogo 2D era diferente", t_y)
    titulo(c, [("Pelo ", False), ("chão", True)], t0 + 0.05, t_y - 0.05)
    titulo(c, [("Na ", False), ("altura", True)], t_y, t_2d - 0.05)
    titulo(c, [("No 2D, na ", False), ("tela", True)], t_2d, t1)
    chao_grama(c, t0 + 0.05, t_2d - 0.05)
    chave = no_chao(c, "Chave", "chave-dourada", 520, 760, 0.45)
    c.mostra(chave, t0 + 0.1, t_2d - 0.05, pop=False)
    gx, gy = chave["transform"]["x"], chave["transform"]["y"]
    c.trilha(chave, "x", [(t_xz + 0.3, gx, SUAVE), (t_xz + 1.2, gx + 300, SUAVE), (t_xz + 2.0, gx + 160, SUAVE)])
    c.trilha(chave, "y", [(t_xz + 1.2, gy, SUAVE), (t_xz + 2.0, gy + 160, SUAVE), (t_y + 0.2, gy + 160, SUAVE),
                         (t_y + 1.0, gy - 120, None)])
    rotulo(c, "x", "x", 980, 700, t_xz + 0.4, t_2d - 0.05, estilo="codigo")
    rotulo(c, "z", "z", 980, 830, t_xz + 1.3, t_2d - 0.05, estilo="codigo")
    rotulo(c, "y", "y", 980, 560, t_y + 0.3, t_2d - 0.05, estilo="codigo")
    tela_2d(c, 160, 330, 1000, 620, t_2d, t1)
    c2 = no_chao(c, "Chave · 2D", "chave-dourada", 660, 860, 0.4)
    c.mostra(c2, t_2d + 0.2, t1, pop=False)
    g2y = c2["transform"]["y"]
    c.trilha(c2, "y", [(t_2d + 0.8, g2y, SUAVE), (t_2d + 1.8, g2y - 300, None)])
    seta(c, "y no 2D", (300, 900), (300, 480), t_2d + 0.8, t1)
    rotulo(c, "y no 2D", "y", 390, 600, t_2d + 1.0, t1, estilo="codigo")
    salvar(c, "o-que-voce-descobriu")

    # 2. Um lugar novo para a chave, na área Ao iniciar (recorte de 504 x 252: o cabeçalho de x 0 a 232, y até 50).
    c, t0, t1 = cena("Um lugar novo", "Agora você vai escolher um lugar novo", "na área Ao iniciar.")
    t_area = p("fica na área Ao iniciar", t0)
    titulo(c, [("Um lugar ", False), ("novo", True)], t0 + 0.05, t_area - 0.05)
    titulo(c, [("Em ", False), ("Ao iniciar", True)], t_area, t1)
    chao_grama(c, t0 + 0.05, t_area - 0.05)
    chave = no_chao(c, "Chave", "chave-dourada", 460, 760, 0.45)
    c.mostra(chave, t0 + 0.1, t_area - 0.05, pop=False)
    gx = chave["transform"]["x"]
    c.trilha(chave, "x", [(t0 + 0.6, gx, SUAVE), (t0 + 1.6, gx + 360, None)])
    anel(c, "Lugar novo", 820, 700, 120, t0 + 1.4, t_area - 0.05, pulsos=2)
    _, w, _ = c.imagem("area-ao-iniciar")
    s_ = 900 / w
    area, _ = c.bloco("area-ao-iniciar", 180, 340, s_, pad=18)
    c.mostra(area, t_area, t1, pop=True)
    moldura(c, "Ao iniciar", 176, 340, 180 + 232 * s_, 340 + 50 * s_, t_area + 0.3, t1)
    salvar(c, "um-lugar-novo")

    # 3. Os três números do bloco Colocar o objeto chave (recorte de 536 x 68: x de 307 a 357, y de 390 a 440,
    # z de 471 a 522). A transcrição ouve "x2", "y1" e "z3", sem o menos.
    c, t0, t1 = cena("Os três números", "Repare nos três números", "investigou na experiência.")
    t_x = p("x2", t0)
    t_y = p("y1", t_x)
    t_z = p("z3", t_y)
    t_sao = p("São o x, o y e o z", t_z)
    titulo(c, [("Três ", False), ("números", True)], t0 + 0.05, t1)
    _, w, _ = c.imagem("bloco-colocar-chave")
    s_ = 1100 / w
    bx, by = 130, 290
    bloco, _ = c.bloco("bloco-colocar-chave", bx, by, s_, pad=16)
    c.mostra(bloco, t0 + 0.05, t1, pop=True)
    for letra, t, (a, b) in (("x", t_x, (307, 357)), ("y", t_y, (390, 440)), ("z", t_z, (471, 522))):
        moldura(c, f"Campo {letra}", bx + (a - 5) * s_, by + 6 * s_, bx + (b + 5) * s_, by + 62 * s_, t, t + 1.4)
    chao_grama(c, t_sao - 0.1, t1)
    chave = no_chao(c, "Chave", "chave-dourada", 640, 860, 0.36)
    c.mostra(chave, t_sao, t1, pop=True)
    eixos(c, 640, 860, t_sao + 0.2, t_sao + 0.5, t_sao + 0.8, t1, comp=200)
    salvar(c, "os-tres-numeros")

    # 4. Só o x mudou: a chave continuou na mesma altura.
    c, t0, t1 = cena("A mesma altura", "e continuou na mesma altura", "não mexeu no y.")
    titulo(c, [("A mesma ", False), ("altura", True)], t0 + 0.05, t1)
    antes = no_chao(c, "Chave · antes", "chave-dourada", 680, 780, 0.68, op=0)
    c.trilha(antes, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 35, None)])
    depois = no_chao(c, "Chave · depois", "chave-dourada", 680, 780, 0.68)
    c.mostra(depois, t0 + 0.05, t1)
    dx = depois["transform"]["x"]
    c.trilha(depois, "x", [(t0 + 0.4, dx, SUAVE), (t0 + 1.2, dx - 330, None)])
    seta(c, "Para a esquerda", (620, 960), (330, 960), t0 + 0.5, t1)
    larg = largura_comum(c, ["x -3", "y 1", "z -2"], estilo="codigo")
    for k, texto in enumerate(("x -3", "y 1", "z -2")):
        rotulo(c, f"Número {k + 1}", texto, 1040, 450 + 150 * k, t0 + 0.1 + 0.15 * k, t1, estilo="codigo",
               largura=larg)
    selo(c, "Igual", 1220, 600, t0 + 0.6, t1, r=38)
    salvar(c, "a-mesma-altura")

    # 5. Encostar na chave ainda não faz nada; a reação vem depois da experiência do contato.
    c, t0, t1 = cena("A reação vem depois", "Por enquanto, encostar na chave", "experiência do contato.")
    t_depois = p("essa reação vem daqui a pouco", t0)
    titulo(c, [("Ainda não faz ", False), ("nada", True)], t0 + 0.05, t_depois - 0.05)
    titulo(c, [("Vem ", False), ("depois", True)], t_depois, t1)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 360, 900, 0.6)
    c.mostra(a, t0 + 0.05, t_depois - 0.05, pop=True)
    chave = no_chao(c, "Chave", "chave-dourada", 600, 900, 0.4)
    c.mostra(chave, t0 + 0.1, t_depois - 0.05, pop=True)
    rotulo(c, "Nada", "?", 480, 360, t0 + 0.4, t_depois - 0.05, estilo="escuro", tam="g")
    palmas(c, 640, 700, t_depois, t1, t_depois + 1.4, s=1.1)
    salvar(c, "a-reacao-vem-depois")


def a2p3():
    """Ilha A2P3, parte de experiência, toda em animação: pegar a chave precisa do encontro, encostar é se tocar de
    verdade, as palmas, a vista de cima (a chave parece em cima do personagem), a pergunta do Dedé, o convite e a
    investigação com o Zappy."""
    # 1. Falta pegar a chave: o jogo precisa perceber quando os dois se encostam.
    c, t0, t1 = cena("Encostar", "Agora a chave tem um lugar novo", "se tocam de verdade.")
    t_perc = p("o jogo precisa perceber", 0)
    t_enc = p("encostar é quando", t_perc)
    titulo(c, [("Pegar a ", False), ("chave", True)], t0 + 0.05, t_perc - 0.05)
    titulo(c, [("O jogo ", False), ("percebe", True)], t_perc, t_enc - 0.05)
    titulo(c, [("Encostar", True)], t_enc, t1)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 260, 920, 0.6)
    a.anda(t0 + 0.2, t_perc - 0.2, (260, 920, 0.6), (560, 920, 0.6))
    a.em(t_enc + 0.3, 560, 920, 0.6)
    a.em(t_enc + 1.0, 640, 920, 0.6, SUAVE)
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None)])
    chave = no_chao(c, "Chave", "chave-dourada", 880, 900, 0.42)
    c.mostra(chave, t0 + 0.1, t1, pop=True)
    o = olho(c, "Olho", 720, 420)
    c.mostra(o, t_perc + 0.1, t_enc - 0.05, pop=True)
    raios(c, "Tocou", 800, 760, 150, t_enc + 1.0, t1)
    selo(c, "De verdade", 1080, 560, t_enc + 1.2, t1)
    salvar(c, "encostar")

    # 2. As palmas: as mãos só fazem barulho quando se tocam de verdade.
    c, t0, t1 = cena("Palmas", "Sabe quando você bate palmas", "se tocam de verdade.", colar=True)
    t_toca = p("quando se tocam", t0)
    titulo(c, [("Bater ", False), ("palmas", True)], t0 + 0.05, t1)
    palmas(c, 640, 760, t0 + 0.1, t1, t_toca + 0.2, s=2.0)
    salvar(c, "palmas")

    # 3. Olhando de cima, a chave parece estar em cima do personagem; o Dedé pergunta se estão encostando.
    c, t0, t1 = cena("Olhando de cima", "Na ilha, olhando de cima", "estão encostando?", colar=True)
    t_parece = p("a chave pode parecer", t0)
    t_dede = p("Será que eles estão", t_parece)
    titulo(c, [("Olhando de ", False), ("cima", True)], t0 + 0.05, t_dede - 0.05)
    areia = c.grupo("Chão visto de cima", 260, 330, [c.rect("areia", 0, 0, 760, 620, "#F3D9A0", rx=180,
                                                           stroke="#E2BF7A", sw=8)], op=0)
    c.nos.append(areia)
    c.mostra(areia, t0 + 0.05, t_dede - 0.05, pop=True)
    figura_solta(c, "Aventureiro de cima", "aventureiro-de-cima", 640, 640, 620, t0 + 0.2, t_dede - 0.05)
    figura_solta(c, "Chave de cima", "chave-de-cima", 640, 640, 460, t_parece, t_dede - 0.05)
    anel(c, "Parece junto", 640, 640, 190, t_parece + 0.3, t_dede - 0.05, pulsos=2)
    # O Dedé, grande à esquerda: a vista de cima pequena e a dúvida na coluna da direita.
    figura_solta(c, "Aventureiro de cima · Dedé", "aventureiro-de-cima", COLUNA - 40, 780, 500, t_dede, t1)
    figura_solta(c, "Chave de cima · Dedé", "chave-de-cima", COLUNA - 40, 780, 380, t_dede + 0.1, t1)
    rotulo(c, "Dúvida", "?", COLUNA, 520, t_dede + 0.4, t1, estilo="escuro", tam="g")
    salvar(c, "olhando-de-cima")

    # 4. O que você acha? Você vai testar.
    c, t0, t1 = cena("Você vai testar", "O que você acha", "testar na experiência.", colar=True)

    def os_dois(t):
        a = no_chao(c, "Aventureiro", "aventureiro-parado", 900, 900, 0.45)
        c.mostra(a, t, t1, pop=True)
        chave = no_chao(c, "Chave", "chave-dourada", 1080, 900, 0.32)
        c.mostra(chave, t + 0.2, t1, pop=True)

    convite(c, t0, t1, p("Isso você vai testar", t0), os_dois)
    salvar(c, "voce-vai-testar")

    # 5. A investigação: encostando de verdade ou só parecendo junto; o Zappy mostra; repita quando quiser.
    c, t0, t1 = cena("Investigar", "Agora você vai investigar", "repetir quando quiser.", colar=True)
    t_parece = p("e quando só", t0)
    t_zappy = p("vai te mostrando", t_parece)
    t_repete = p("e você pode repetir", t_zappy)
    titulo(c, [("Sua ", False), ("investigação", True)], t0 + 0.05, t_zappy - 0.05)
    titulo(c, [("O Zappy ", False), ("mostra", True)], t_zappy, t1)
    # De lado: no chão juntos (encostando) e a chave lá no alto (só parece junto, visto de cima).
    for k, x in enumerate((380, 900)):
        a = no_chao(c, f"Aventureiro {k + 1}", "aventureiro-parado", x, 900, 0.5)
        c.mostra(a, t0 + 0.2 + 0.3 * k, t_zappy - 0.05, pop=True)
        ch = no_chao(c, f"Chave {k + 1}", "chave-dourada", x + 150, 900, 0.32)
        c.mostra(ch, t0 + 0.3 + 0.3 * k, t_zappy - 0.05)
        if k:
            gy = ch["transform"]["y"]
            c.trilha(ch, "y", [(t0 + 1.2, gy, SUAVE), (t0 + 2.4, gy - 260, None)])
    larg = largura_comum(c, ["Encostando?", "Só parece?"])
    rotulo(c, "Encostando", "Encostando?", 450, 420, t0 + 0.6, t_zappy - 0.05, estilo="acao", largura=larg)
    rotulo(c, "Só parece", "Só parece?", 970, 420, t_parece + 0.2, t_zappy - 0.05, estilo="reacao", largura=larg)
    zappy_mostra(c, t_zappy, t_repete, t1)
    salvar(c, "investigar")


def a2p4():
    """Ilha A2P4: o encontro ainda sem reação, o que a experiência do contato mostrou (no chão e na altura), a área
    Quando acontecer, o bloco que percebe o encontro (o chão, a altura e os nomes), a pergunta do Dedé (a chave some
    só nesta partida) e o outro caminho depois do R."""
    # 1. A chave continua ali: o jogo ainda não tem reação para o encontro.
    c, t0, t1 = cena("Sem reação", "porque o jogo ainda não tem", "para esse encontro.")
    titulo(c, [("Ainda sem ", False), ("reação", True)], t0 + 0.05, t1)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 480, 920, 0.62)
    c.mostra(a, t0 + 0.05, t1, pop=True)
    chave = no_chao(c, "Chave", "chave-dourada", 720, 920, 0.42)
    c.mostra(chave, t0 + 0.1, t1, pop=True)
    rotulo(c, "Nada", "?", 600, 360, t0 + 0.4, t1, estilo="escuro", tam="g")
    salvar(c, "sem-reacao")

    # 2. O que a experiência mostrou: só vale encostar no chão e também na altura.
    c, t0, t1 = cena("No chão e na altura", "Lembra da experiência", "perceber esse encontro!")
    t_chao = p("no chão", t0)
    t_alt = p("e também na altura", t_chao)
    t_agora = p("Agora a gente vai fazer", t_alt)
    titulo(c, [("Lembra do ", False), ("contato", True), ("?", False)], t0 + 0.05, t_chao - 0.05)
    titulo(c, [("No ", False), ("chão", True)], t_chao, t_alt - 0.05)
    titulo(c, [("E na ", False), ("altura", True)], t_alt, t_agora - 0.05)
    titulo(c, [("O seu jogo vai ", False), ("perceber", True)], t_agora, t1)
    vai = Personagem(c, "Aventureiro · encontro")
    vai.em(t0, 260, 920, 0.6)
    vai.anda(t0 + 0.4, t_chao - 0.6, (260, 920, 0.6), (620, 920, 0.6))
    vai.fechar()
    c.trilha(vai.g, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None), (t_chao - 0.3, 100, None),
                                (t_chao - 0.05, 0, None)])
    ch0 = no_chao(c, "Chave · encontro", "chave-dourada", 860, 900, 0.4)
    c.mostra(ch0, t0 + 0.2, t_chao - 0.05, pop=True)
    palmas(c, 1080, 560, t0 + 0.6, t_chao - 0.05, t_chao - 0.9, s=0.6)
    for k, (x, alto, ok, t) in enumerate(((380, 0, True, t_chao), (900, 260, False, t_alt))):
        a = no_chao(c, f"Aventureiro {k + 1}", "aventureiro-parado", x, 900, 0.5)
        c.mostra(a, t + 0.1, t1, pop=True)
        ch = no_chao(c, f"Chave {k + 1}", "chave-dourada", x + 150, 900 - alto, 0.32)
        c.mostra(ch, t + 0.2, t1, pop=True)
        selo(c, f"Vale {k + 1}", x + 60, 430, t + 0.5, t1, ok=ok)
    salvar(c, "no-chao-e-na-altura")

    # 3. Os encontros ficam na área Quando acontecer (recorte de 394 x 262: o cabeçalho até y 58).
    c, t0, t1 = cena("Os encontros", "Os encontros ficam na área", "área Quando acontecer.")
    titulo(c, [("Em ", False), ("Quando acontecer", True)], t0 + 0.05, t1)
    _, w, _ = c.imagem("area-quando-acontecer")
    s_ = 640 / w
    area, _ = c.bloco("area-quando-acontecer", 200, 330, s_, pad=18)
    c.mostra(area, t0 + 0.05, t1, pop=True)
    moldura(c, "Quando acontecer", 196, 330, 200 + 394 * s_, 330 + 58 * s_, t0 + 0.4, t1)
    o = olho(c, "Olho", 1050, 560)
    c.mostra(o, t0 + 0.3, t1, pop=True)
    salvar(c, "os-encontros")

    # 4. O bloco que percebe o encontro: confere o chão e a altura; os nomes certos (recorte de 454 x 148:
    # "personagem" de x 101 a 233, "chave" de 366 a 437, y de 15 a 63).
    c, t0, t1 = cena("O bloco que percebe", "Como na experiência do contato", "personagem e chave.")
    t_chao = p("o lugar no chão", t0)
    t_alt = p("e a altura", t_chao)
    t_nomes = p("com os nomes certos", t_alt)
    titulo(c, [("Confere o ", False), ("chão", True)], t0 + 0.05, t_alt - 0.05)
    titulo(c, [("E a ", False), ("altura", True)], t_alt, t_nomes - 0.05)
    titulo(c, [("Os nomes ", False), ("certos", True)], t_nomes, t1)
    _, w, _ = c.imagem("bloco-encontro")
    s_ = 820 / w
    bx, by = 140, 330
    bloco, _ = c.bloco("bloco-encontro", bx, by, s_, pad=16)
    c.mostra(bloco, t0 + 0.05, t1, pop=True)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 300, 980, 0.38)
    c.mostra(a, t_chao, t_nomes - 0.05, pop=True)
    chave = no_chao(c, "Chave", "chave-dourada", 470, 980, 0.28)
    c.mostra(chave, t_chao + 0.15, t_nomes - 0.05, pop=True)
    selo(c, "Chão", 700, 880, t_chao + 0.4, t_nomes - 0.05)
    selo(c, "Altura", 860, 880, t_alt + 0.3, t_nomes - 0.05)
    moldura(c, "personagem", bx + 96 * s_, by + 10 * s_, bx + 238 * s_, by + 68 * s_, t_nomes + 0.2, t1)
    moldura(c, "chave", bx + 361 * s_, by + 10 * s_, bx + 442 * s_, by + 68 * s_, t_nomes + 0.6, t1)
    salvar(c, "o-bloco-que-percebe")

    # 5. O Dedé pergunta se a chave some para sempre: não, só nesta partida.
    c, t0, t1 = cena("Só nesta partida", "A chave some para sempre", "desta partida.")
    t_nao = p("Não, ela só sai", t0)
    figura_solta(c, "Chave · Dedé", "chave-dourada", COLUNA, 760, 200, t0 + 0.05, t_nao - 0.05)
    rotulo(c, "Dúvida", "?", COLUNA, 500, t0 + 0.3, t_nao - 0.05, estilo="escuro", tam="g")
    titulo(c, [("Só nesta ", False), ("partida", True)], t_nao, t1)
    jogo(c, 200, 360, 900, t_nao, t1)
    salvar(c, "so-nesta-partida")

    # 6. Depois do R, a chave volta e dá para pegar de novo por outro caminho.
    c, t0, t1 = cena("Outro caminho", "A chave volta", "por outro caminho.")
    t_outro = p("por outro caminho", t0)
    titulo(c, [("Outro ", False), ("caminho", True)], t0 + 0.05, t1)
    chave = no_chao(c, "Chave", "chave-dourada", 940, 720, 0.58)
    c.mostra(chave, t0 + 0.05, t1, pop=True)
    raios(c, "Voltou", 940, 600, 170, t0 + 0.2, t0 + 1.6)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 300, 960, 0.66)
    c.mostra(a, t0 + 0.1, t1, pop=True)
    trilha(c, "Caminho 1", (380, 860), (560, 520), (820, 600), t0 + 0.6, t1)
    trilha(c, "Caminho 2", (400, 920), (700, 960), (860, 760), t_outro, t1)
    salvar(c, "outro-caminho")


def a2p5():
    """Ilha A2P5: sumir não é guardar, a variável temChave, começar sem a chave, sim ou não (verdadeiro ou falso),
    a outra metade (pegou, verdadeiro), os dois lugares e a pergunta do Dedé (o farol usa na próxima aula)."""
    # 1. Sumir não é a mesma coisa que guardar; temChave responde se o personagem tem a chave.
    c, t0, t1 = cena("Sumir não é guardar", "A chave já some", "se o personagem tem a chave.")
    t_guardar = p("para guardar a gente usa", 0)
    titulo(c, [("Sumir não é ", False), ("guardar", True)], t0 + 0.05, t_guardar - 0.05)
    titulo(c, [("A variável ", False), ("temChave", True)], t_guardar, t1)
    t_resp = p("a variável que responde", t_guardar)
    chave = no_chao(c, "Chave", "chave-dourada", 380, 760, 0.62)
    c.trilha(chave, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None), (t0 + 1.2, 100, None),
                                (t0 + 1.6, 25, None), (t_guardar - 0.3, 25, None), (t_guardar - 0.05, 0, None)])
    larg = largura_comum(c, ["Sumir", "Guardar"])
    rotulo(c, "Sumir", "Sumir", 380, 900, t0 + 0.4, t_guardar - 0.05, estilo="reacao", largura=larg)
    rotulo(c, "Guardar", "Guardar", 900, 900, t0 + 1.4, t_guardar - 0.05, estilo="acao", largura=larg)
    selo(c, "Diferente", 640, 720, t0 + 1.8, t_guardar - 0.05, ok=False)
    caixa_var(c, "guardar", "?", 900, 680, [], t0 + 1.4, t_guardar - 0.05, w=360)
    caixa_var(c, "temChave", "temChave", 860, 560, [(t_guardar + 0.4, "?")], t_guardar, t1, w=520)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 360, 960, 0.6)
    c.mostra(a, t_resp, t1, pop=True)
    ch = no_chao(c, "Chave · tem?", "chave-dourada", 600, 960, 0.4)
    c.mostra(ch, t_resp + 0.3, t1, pop=True)
    selo(c, "Tem a chave", 860, 820, t_resp + 0.8, t1)
    salvar(c, "sumir-nao-e-guardar")

    # 2. A partida começa sem a chave: temChave falso.
    c, t0, t1 = cena("Começar sem a chave", "Primeiro, a partida precisa", "começar sem a chave.", colar=True)
    titulo(c, [("Começa sem a ", False), ("chave", True)], t0 + 0.05, t1)
    a = no_chao(c, "Aventureiro", "aventureiro-parado", 360, 940, 0.62)
    c.mostra(a, t0 + 0.05, t1, pop=True)
    caixa_var(c, "temChave", "temChave", 880, 660, [(t0 + 0.4, "falso")], t0 + 0.1, t1, w=520)
    salvar(c, "comecar-sem-a-chave")

    # 3. temChave guarda sim ou não: verdadeiro ou falso (o 0 sai). A transcrição ouve "tem chave", separado.
    c, t0, t1 = cena("Sim ou não", "mas tem chave guarda", "verdadeiro ou falso.")
    t_vf = p("verdadeiro ou falso", t0)
    titulo(c, [("Sim ou ", False), ("não", True)], t0 + 0.05, t1)
    chave = no_chao(c, "Chave", "chave-dourada", 260, 680, 0.55)
    c.mostra(chave, t0 + 0.1, t1, pop=True)
    caixa_var(c, "temChave", "temChave", 760, 560, [(t0 + 0.1, "0"), (t_vf, "?")], t0 + 0.05, t1, w=560)
    selo(c, "Não é número", 1120, 560, t0 + 0.5, t_vf - 0.05, ok=False)
    larg = largura_comum(c, ["Verdadeiro", "Falso"], tam="g")
    rotulo(c, "Verdadeiro", "Verdadeiro", 560, 850, t_vf, t1, estilo="acao", tam="g", largura=larg)
    rotulo(c, "Falso", "Falso", 1000, 850, t_vf + 0.4, t1, estilo="reacao", tam="g", largura=larg)
    selo(c, "Sim", 560, 980, t_vf + 0.3, t1, r=36)
    selo(c, "Não", 1000, 980, t_vf + 0.7, t1, ok=False, r=36)
    salvar(c, "sim-ou-nao")

    # 4. A outra metade: quando o personagem pega a chave, temChave vira verdadeiro.
    c, t0, t1 = cena("A outra metade", "Agora a outra metade", "vira verdadeiro.")
    t_pega = p("quando o personagem pega", t0)
    t_vira = p("vira verdadeiro", t_pega)
    titulo(c, [("A outra ", False), ("metade", True)], t0 + 0.05, t1)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 280, 940, 0.55)
    a.anda(t_pega, t_vira - 0.2, (280, 940, 0.55), (520, 940, 0.55))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None)])
    chave = no_chao(c, "Chave", "chave-dourada", 650, 920, 0.38)
    c.trilha(chave, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None), (t_vira - 0.1, 100, None),
                                (t_vira + 0.2, 0, None)])
    raios(c, "Pegou", 650, 820, 120, t_vira - 0.1, t1)
    caixa_var(c, "temChave", "temChave", 960, 600, [(t0 + 0.3, "falso"), (t_vira, "verdadeiro")], t0 + 0.1, t1,
              w=420)
    salvar(c, "a-outra-metade")

    # 5. Os dois lugares, e a pergunta do Dedé: jogando você não vê; quem usa é o farol, na próxima aula.
    c, t0, t1 = cena("Os dois lugares", "Olha os dois lugares", "na próxima aula.")
    t_pegar = p("ao pegar a chave verdadeiro", t0)
    t_dede = p("Como eu vejo", t_pegar)
    t_resp = p("Jogando, você não vê", t_dede)
    t_farol = p("Quem vai usar essa informação", t_resp)
    titulo(c, [("Dois ", False), ("lugares", True)], t0 + 0.05, t_dede - 0.05)
    _, w1, _ = c.imagem("bloco-criar-temchave")
    b1, _ = c.bloco("bloco-criar-temchave", 160, 400, 760 / w1, pad=14)
    c.mostra(b1, t0 + 0.1, t_dede - 0.05, pop=True)
    _, w2, _ = c.imagem("bloco-alterar-temchave")
    b2, _ = c.bloco("bloco-alterar-temchave", 160, 680, 800 / w2, pad=14)
    c.mostra(b2, t_pegar, t_dede - 0.05, pop=True)
    larg = largura_comum(c, ["Começo", "Pegou"])
    rotulo(c, "Começo", "Começo", 1110, 450, t0 + 0.3, t_dede - 0.05, estilo="termo", largura=larg)
    rotulo(c, "Pegou", "Pegou", 1110, 730, t_pegar + 0.2, t_dede - 0.05, estilo="acao", largura=larg)
    # O Dedé, grande à esquerda: a variável e a dúvida na coluna da direita.
    caixa_var(c, "temChave · Dedé", "temChave", COLUNA, 760, [(t_dede + 0.3, "?")], t_dede, t_resp - 0.05, w=360)
    titulo(c, [("Guardado por ", False), ("dentro", True)], t_resp, t1)
    jogo(c, 140, 360, 700, t_resp, t1)
    caixa_var(c, "temChave · guardada", "temChave", 640, 900, [(t_resp + 0.4, "verdadeiro")], t_resp + 0.2,
              t1, w=400)
    figura_solta(c, "Farol", "farol-listrado-aceso", 1110, 640, 220, t_farol, t1)
    seta(c, "Para o farol", (860, 900), (1010, 760), t_farol + 0.3, t1)
    salvar(c, "os-dois-lugares")


def a2p6():
    """Ilha A2P6: o aviso é a variável aviso (para mudar o aviso, muda o texto), o valor vira mensagem, você
    programou (o lugar em 3D e o pegar a chave) e a próxima aula (o farol confere a chave)."""
    # 1. O aviso mostra o texto da variável aviso; para mudar o aviso, muda o texto.
    c, t0, t1 = cena("O aviso é uma variável", "O aviso mostra o texto", "no encontro com a chave.")
    t_mudar = p("para mudar o aviso", t0)
    titulo(c, [("A variável ", False), ("aviso", True)], t0 + 0.05, t_mudar - 0.05)
    titulo(c, [("Muda o ", False), ("texto", True)], t_mudar, t1)
    jogo(c, 140, 330, 760, t0 + 0.05, t1)
    caixa_var(c, "aviso", "aviso", 1050, 760, [(t0 + 0.4, "Texto"), (t_mudar + 0.3, "Novo!")], t0 + 0.2, t1, w=380)
    seta(c, "Sobe", (930, 660), (640, 390), t0 + 0.8, t1)
    salvar(c, "o-aviso-e-uma-variavel")

    # 2. O valor vem com um número, mas o aviso é uma mensagem: um texto no lugar do número.
    c, t0, t1 = cena("Uma mensagem", "O valor vem com um número", "por um texto.")
    t_msg = p("o aviso é uma mensagem", t0)
    titulo(c, [("Um ", False), ("número", True), ("?", False)], t0 + 0.05, t_msg - 0.05)
    titulo(c, [("Uma ", False), ("mensagem", True)], t_msg, t1)
    caixa_var(c, "aviso · número", "aviso", 560, 620, [(t0 + 0.2, "1")], t0 + 0.05, t_msg - 0.05, w=460)
    selo(c, "Número não", 900, 620, t0 + 0.6, t_msg - 0.05, ok=False)
    caixa_var(c, "aviso · mensagem", "aviso", 640, 500, [(t_msg + 0.3, "Você pegou a chave!")], t_msg, t1, w=980)
    jogo(c, 330, 650, 620, t_msg + 0.5, t1)
    seta(c, "Para o aviso", (1000, 590), (900, 700), t_msg + 0.8, t1)

    salvar(c, "uma-mensagem")

    # 3. Pronto: você escolheu um lugar em 3D para a chave e ensinou o personagem a pegar a chave.
    c, t0, t1 = cena("Você programou", "Pronto, você escolheu", "a pegar a chave.")
    t_pegar = p("e ensinou o personagem", t0)
    titulo(c, [("Você ", False), ("programou", True), ("!", False)], t0 + 0.05, t1)
    chave = no_chao(c, "Chave", "chave-dourada", 760, 900, 0.42)
    c.trilha(chave, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None), (t_pegar + 1.4, 100, None),
                                (t_pegar + 1.7, 0, None)])
    for k, letra in enumerate("xyz"):
        rotulo(c, f"Número {letra}", letra, 560 + 200 * k, 560, t0 + 0.3 + 0.2 * k, t_pegar - 0.05, estilo="codigo")
    a = Personagem(c, "Aventureiro")
    a.em(t0, 260, 940, 0.55)
    a.anda(t_pegar, t_pegar + 1.4, (260, 940, 0.55), (640, 930, 0.55))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.1, 0, None), (t0 + 0.35, 100, None)])
    raios(c, "Pegou", 760, 800, 140, t_pegar + 1.4, t1)
    zappy_vivo(c, "celebrando", 960, 380, 300, t_pegar + 1.5, t1)
    salvar(c, "voce-programou")

    # 4. Na próxima aula, o farol vai conferir se o personagem está com a chave.
    c, t0, t1 = cena("Na próxima aula", "Na próxima aula, o farol", "está com a chave.")
    titulo(c, [("Na próxima ", False), ("aula", True)], t0 + 0.05, t1)
    figura_solta(c, "Farol", "farol-listrado", 1000, 640, 260, t0 + 0.05, t1)
    a = Personagem(c, "Aventureiro")
    a.em(t0, 260, 940, 0.55)
    a.anda(t0 + 0.4, t1 - 0.6, (260, 940, 0.55), (760, 920, 0.5))
    a.fechar()
    c.trilha(a.g, "opacity", [(t0 + 0.05, 0, None), (t0 + 0.3, 100, None)])
    caixa_var(c, "temChave", "temChave", 560, 470, [(t0 + 0.6, "?")], t0 + 0.4, t1, w=380)
    salvar(c, "na-proxima-aula")


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (2, 1): a2p1, (2, 2): a2p2, (2, 3): a2p3,
          (2, 4): a2p4, (2, 5): a2p5, (2, 6): a2p6}
PARTES[(AULA, PARTE)]()
