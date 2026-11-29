"""Cenas de conceito de A Chave do Farol no kit aprovado (28/11/2026), o modelo do Cadê Todo Mundo: o fundo do curso
(artes/fundo-farol.png, a "Paisagem verde com farol e veleiro" que a Helena mandou), título solto com marca-texto,
cada coisa na palavra da fala, o Zappy de verdade e o jogo 2D desenhado com as artes do projeto do Estúdio do curso
(edicao/artes_do_projeto.py sobre docs/aulas-interativas/faisca/desafio-primeiro-jogo/projeto-final.szproject.json,
na pasta de blocos de cada parte), pela classe Painel de moedas_cena (o mesmo jogo do Farol 2D: personagem em
(21, 141), chave em (211, 53), farol em (328, 40) e veleiro em (392, 240), no palco de 480 x 360).

Uso: farol-conceitos.py <aula> <parte> <base.edisvg> <pasta dos blocos> <pasta de saída (pecas da parte)>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edisvg_cena import AMARELO, BRANCO, NOITE, SUAVE, TINTA, VAIVEM, VERDE, Cena, mao_toque, nid  # noqa: E402
from kit_cena import (  # noqa: E402
    AMARELO_DEGRAU,
    anel,
    anotacao,
    balao_fala,
    caixa_surpresa,
    icone,
    largura_comum,
    moldura,
    raios,
    rotulo,
    selo,
    seta,
    titulo,
    trilha,
)
from ilha_cena import variavel  # noqa: E402
from moedas_cena import Painel  # noqa: E402
from tempos_da_voz import Voz  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402

AULA, PARTE = int(sys.argv[1]), int(sys.argv[2])
BASE, BLOCOS, SAIDA = sys.argv[3:6]
voz = Voz.da_parte("farol", AULA, PARTE)
fim_anterior = 0.0
numero = 0
CENA_ATUAL = [None]
FUNDO = "fundo-farol"
# A capa cobre os primeiros 3 s; a cena começa no fim dela.
FIM_DA_CAPA = 3.0
# O personagem no jogo: (x, y) do canto de cima do sprite de 64 px no palco de 480 x 360.
INICIO = (21, 141)
CHAVE = (211, 53)


def cena(nome, comeco, final, colar=False, desde=0.0, atraso=0.0):
    """colar: a cena começa onde a anterior acaba (parte de experiência: nada da tela entre duas cenas). desde: não
    começa antes desse segundo (o Expandir do começo, que a criança vê acontecer na tela). atraso: começa um pouco
    depois da frase, para o destaque do bloco que a gravação acabou de apontar ficar na tela antes da cena (o montar.py
    tira o destaque que não tem 0,8 s)."""
    global fim_anterior
    t0, t1 = voz.trecho(comeco, final, depois=fim_anterior)
    t0 = max(t0, FIM_DA_CAPA, desde) + atraso
    # Menos de 1,5 s de tela entre duas cenas vira uma piscada: a cena começa onde a anterior acaba.
    if fim_anterior and (colar or 0 < t0 - fim_anterior < 1.5):
        t0 = fim_anterior
    # Do mesmo jeito, a primeira cena que começa logo depois da capa encosta nela (Farol A4P2, 29/11/2026: a cena
    # em 3,07 s deixava 67 ms de tela piscando entre a capa e a cena).
    elif not fim_anterior and 0 < t0 - FIM_DA_CAPA < 1.5:
        t0 = FIM_DA_CAPA
    fim_anterior = t1
    CENA_ATUAL[0] = Cena(f"Conceito · {nome}", t0, t1, BASE, BLOCOS, SAIDA, fundo=FUNDO)
    return CENA_ATUAL[0], t0, t1


def salvar(c, slug):
    global numero
    numero += 1
    c.salvar(f"conceito-{numero}-{slug}")


def p(frase, depois):
    return voz.palavra(frase, depois)


def anda(t0, t1, de, para, passo=0.25):
    """O caminho de `de` até `para` em passinhos, de t0 a t1: [(t, x, y), ...]."""
    n = max(1, int((t1 - t0) / passo))
    return [(t0 + (t1 - t0) * k / n, de[0] + (para[0] - de[0]) * k / n, de[1] + (para[1] - de[1]) * k / n)
            for k in range(n + 1)]


def setas(c, painel, t0, t1, apertos=()):
    """As quatro setas do canto de baixo do jogo (como os controles clássicos desenham) e a seta da direita acendendo
    em amarelo nos intervalos `apertos` [(a, b), ...]."""
    lado = 20 * painel.s
    centros = {"cima": (60, 290), "baixo": (60, 334), "esquerda": (38, 312), "direita": (82, 312)}
    pontas = {"cima": [(0, -7), (7, 5), (-7, 5)], "baixo": [(0, 7), (7, -5), (-7, -5)],
              "esquerda": [(-7, 0), (5, -7), (5, 7)], "direita": [(7, 0), (-5, -7), (-5, 7)]}
    for nome, (x, y) in centros.items():
        cx, cy = painel.ponto(x, y)
        filhos = [c.rect("tecla", -lado / 2, -lado / 2, lado, lado, NOITE, rx=6 * painel.s, op=78),
                  c.poly("ponta", [(px * painel.s, py * painel.s) for px, py in pontas[nome]], BRANCO)]
        g = c.grupo(f"Seta {nome}", cx, cy, filhos, op=0)
        c.nos.append(g)
        c.mostra(g, t0, t1)
        if nome == "direita" and apertos:
            acesa = c.grupo("Seta direita · apertada", cx, cy, [
                c.rect("tecla", -lado / 2, -lado / 2, lado, lado, AMARELO, rx=6 * painel.s),
                c.poly("ponta", [(px * painel.s, py * painel.s) for px, py in pontas[nome]], TINTA)], op=0)
            c.nos.append(acesa)
            chaves = [(t0, 0, None)]
            for a, b in apertos:
                chaves += [(a - 0.01, 0, None), (a, 100, None), (b, 100, None), (b + 0.01, 0, None)]
            c.trilha(acesa, "opacity", chaves)
    return painel.ponto(82, 312)


def tecla(c, nome, x, y, tam, apertada, t0, t1=None):
    """Uma seta grande num quadradinho, como ícone: apertada em amarelo, solta em branco."""
    fill, cor, degrau = (AMARELO, TINTA, AMARELO_DEGRAU) if apertada else (BRANCO, TINTA, "#B9C6D9")
    k = tam / 300
    filhos = [c.rect("degrau", 0, 12 * k, tam, tam, degrau, rx=56 * k), c.rect("fundo", 0, 0, tam, tam, fill, rx=56 * k),
              c.poly("seta", [(x_ * k, y_ * k) for x_, y_ in [(90, 150), (170, 80), (170, 120), (220, 120), (220, 180),
                                                               (170, 180), (170, 220)]], cor)]
    filhos[2]["attrs"]["points"] = " ".join(f"{(300 - a) * k:.1f},{b * k:.1f}" for a, b in
                                             [(90, 150), (170, 80), (170, 120), (220, 120), (220, 180), (170, 180),
                                              (170, 220)])
    g = c.grupo(f"Tecla · {nome}", x, y, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def folha(c, nome, x, y, w, h, t0, t1, px, pulo=False):
    """Uma folha do bloquinho (cartão branco) com o personagem em px (0 a 1 da largura)."""
    filhos = [c.rect("degrau", 0, 10, w, h, "#B9C6D9", rx=28), c.rect("folha", 0, 0, w, h, BRANCO, rx=28),
              c.rect("chão", 24, h - 70, w - 48, 14, "#DCE6F2", rx=7)]
    g = c.grupo(f"Folha · {nome}", x, y, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1)
    aid, pw, ph = c.imagem("aventureiro")
    lado = h * 0.55
    img = {"id": f"{g['id']}-p", "name": "aventureiro", "tag": "image", "assetId": aid,
           "attrs": {"x": "0", "y": "0", "width": str(pw), "height": str(ph)}, "text": "", "children": [],
           "transform": {"x": 0, "y": 0, "rotation": 0, "sx": 1, "sy": 1, "opacity": 100}, "visible": True,
           "locked": False}
    pg = c.grupo(f"Folha · {nome} · personagem", x + 24 + (w - 48 - lado) * px, y + h - 70 - lado, [img], op=0,
                 s=lado / pw)
    c.nos.append(pg)
    c.mostra(pg, t0, t1)
    return g


# ── Aula 1 ─────────────────────────────────────────────────────────────────────────────────────────────────
def a1p1():
    """Farol A1P1: o jogo apresentado (a capa cobre o começo) e, no fim, o caminho que fica para a criança e a
    surpresa do fim do curso."""
    # 1. A Chave do Farol: o jogo pronto, o barco, o farol apagado e a chave.
    c, t0, t1 = cena("A Chave do Farol", "Oi! Neste desafio", "vamos ver como ele funciona.")
    t_ver = p("vamos ver como ele funciona", 0)
    titulo(c, [("A Chave do ", False), ("Farol", True)], t0 + 0.05, t1)
    painel = Painel(c, t0 + 0.05, t1)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    # A chave do título ganha o anel (raios em volta do farol o deixavam com cara de aceso, e no jogo ele começa
    # apagado).
    anel(c, "A chave", *painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16), 58, t0 + 0.6, t1)
    salvar(c, "a-chave-do-farol")

    # 2. O caminho fica para você descobrir; e a surpresa do fim do curso, na caixa que chacoalha.
    c, t0, t1 = cena("A surpresa", "Já o caminho até a chave", "do seu jeito.")
    t_desc = p("descobrir", t0)
    t_coisa = p("E tem uma coisa esperando", t_desc)
    t_fim = p("lá no fim deste curso", t_coisa)
    t_surpresa = p("uma surpresa", t_fim)
    t_jeito = p("para deixar o jogo do seu jeito", t_surpresa)
    fim_jogo = t_coisa - 0.05
    titulo(c, [("O caminho é ", False), ("seu", True)], t0 + 0.05, t_desc - 0.05)
    titulo(c, [("Para você ", False), ("descobrir", True)], t_desc, fim_jogo)
    titulo(c, [("Mais uma ", False), ("coisa", True)], t_coisa, t_surpresa - 0.05)
    titulo(c, [("Uma ", False), ("surpresa", True), (" no fim", False)], t_surpresa, t1)
    painel = Painel(c, t0 + 0.05, fim_jogo)
    painel.cenario(t0 + 0.1, fim_jogo)
    painel.personagem(t0 + 0.1, fim_jogo, [(t0, *INICIO)])
    a = painel.ponto(INICIO[0] + 32, INICIO[1] + 20)
    k = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16)
    f = painel.ponto(404, 150)
    trilha(c, "Até a chave", a, ((a[0] + k[0]) / 2, a[1] - 90), k, t0 + 0.4, fim_jogo, n=9)
    trilha(c, "Até o farol", k, ((k[0] + f[0]) / 2, k[1] - 60), f, t0 + 0.9, fim_jogo, n=9)
    for n_, (x, y) in enumerate([((a[0] + k[0]) / 2, a[1] - 150), ((k[0] + f[0]) / 2, k[1] - 120)]):
        rotulo(c, f"Qual caminho {n_ + 1}", "?", x, y, t_desc + 0.2 + 0.3 * n_, fim_jogo, estilo="escuro", tam="g",
               )
    _, cabeca = zappy_vivo(c, "falando", 110, 500, 300, t_coisa, t1, falas=[(t_jeito, t1 - 0.2)])
    rotulo(c, "No fim do curso", "No fim do curso", 860, 470, t_fim, t1, estilo="termo")
    caixa_surpresa(c, 860, 930, t_surpresa, t1, chacoalha=[t_surpresa + 0.6, t_jeito + 0.6])
    balao_fala(c, "Do seu jeito", "Seu jogo do seu jeito!", cabeca, t_jeito, t1, tam=40, maxw=360)
    salvar(c, "a-surpresa")


def a1p2():
    """Farol A1P2: o Passo a passo do projeto de verdade (a capa e uma página dupla do PDF do curso)."""
    c, t0, t1 = cena("Volte aqui", "Por isso, se você esquecer algum passo", "abrir o material.")
    t_esq = p("esquecer algum passo", t0)
    t_volta = p("é só voltar aqui", t_esq)
    t_abrir = p("abrir o material", t_volta)
    titulo(c, [("Esqueceu um ", False), ("passo", True), ("?", False)], t0 + 0.05, t_volta - 0.05)
    titulo(c, [("Volte ao ", False), ("material", True)], t_volta, t1)
    zappy_vivo(c, "pensando", 110, 520, 300, t0 + 0.1, t1)
    capa, _ = c.bloco("material-farol-capa", 640, 300, 0.625, fundo=BRANCO, pad=12)
    c.mostra(capa, t0 + 0.2, t_abrir + 0.35, pop=True)
    mao_toque(c, [(t_abrir, 640 + 274 * 0.625, 300 + 500 * 0.625)], t_volta + 0.4, t_abrir + 0.6)
    paginas, _ = c.bloco("material-farol-paginas", 470, 300, 0.62, fundo=BRANCO, pad=12)
    c.mostra(paginas, t_abrir + 0.3, t1, pop=True)
    salvar(c, "volte-aqui")

    c, t0, t1 = cena("Guardar", "o material e consultar onde quiser", "consultar onde quiser.")
    t_onde = p("onde quiser", t0)
    titulo(c, [("Leia ", False), ("onde quiser", True)], t0 + 0.05, t1)
    capa, _ = c.bloco("material-farol-capa", 300, 330, 0.5, fundo=BRANCO, pad=10)
    c.mostra(capa, t0 + 0.05, t1)
    c.trilha(capa, "x", [(t0 + 0.4, 300, SUAVE), (t0 + 1.0, 560, None)])
    c.trilha(capa, "y", [(t0 + 0.4, 330, SUAVE), (t0 + 1.0, 420, None)])
    for prop in ("sx", "sy"):
        c.trilha(capa, prop, [(t0 + 0.4, 1.0, SUAVE), (t0 + 1.0, 0.55, None)])
    seta(c, "Baixar", (900, 330), (900, 560), t0 + 0.1, t1)
    pasta = c.grupo("Pasta", 900, 760, [c.rect("degrau", -200, -84, 400, 220, AMARELO_DEGRAU, rx=26),
                                         c.rect("aba", -180, -112, 150, 56, "#F2B33D", rx=16),
                                         c.rect("pasta", -200, -90, 400, 220, AMARELO, rx=26)], op=0)
    c.nos.append(pasta)
    c.mostra(pasta, t0 + 0.2, t1, pop=True)
    selo(c, "Guardado", 1060, 650, t_onde, t1)
    salvar(c, "guardar")


def a1p3():
    """Farol A1P3, parte de experiência, toda em animação: o desenho animado (folhas que passam rápido), o quadro e
    o passinho, o jogo olhando a seta (apertada e solta) e a investigação com o Zappy."""
    # 1. O desenho animado: desenhos parados passando rápido; de um para o outro, só um pouco de lugar.
    c, t0, t1 = cena("Desenho animado", "Você já reparou como um desenho animado", "muda só um pouco de lugar.")
    t_parados = p("vários desenhos parados", t0)
    t_rapido = p("passando bem rápido", t_parados)
    t_pouco = p("muda só um pouco de lugar", t_rapido)
    titulo(c, [("Um ", False), ("desenho animado", True)], t0 + 0.05, t_pouco - 0.05)
    titulo(c, [("Só um ", False), ("pouquinho", True)], t_pouco, t1)
    W, H, X, Y = 640, 420, 330, 340
    # Antes de passar rápido: três folhas em leque, paradas, entrando uma por vez desde o título (antes, os 3 s
    # até "desenhos parados" ficavam só com o título).
    passo_leque = max(0.25, (t_parados - t0 - 0.4) / 3)
    for k in range(3):
        folha(c, f"Leque {k + 1}", X - 120 + 120 * k, Y + 30 - 15 * k, W, H, t0 + 0.4 + passo_leque * k,
              t_rapido - 0.05,
              0.15 + 0.12 * k)
    # Passando bem rápido: uma folha por vez, o personagem um pouco mais adiante em cada uma.
    n, passo = 8, 0.14
    for k in range(n):
        a = t_rapido + k * passo
        b = a + passo if k < n - 1 else t_pouco - 0.05
        folha(c, f"Rápida {k + 1}", X, Y, W, H, a, b, 0.05 + 0.11 * k)
    # Só um pouco: duas folhas lado a lado, com a seta curtinha entre os dois lugares.
    folha(c, "Antes", 150, 380, 460, 320, t_pouco, t1, 0.35)
    folha(c, "Depois", 680, 380, 460, 320, t_pouco + 0.3, t1, 0.48)
    rotulo(c, "Um pouco", "Um pouco mais adiante", 910, 820, t_pouco + 0.6, t1, estilo="acao")
    salvar(c, "desenho-animado")

    # 2. O quadro: cada desenho é um quadro; o jogo desenha um atrás do outro; em cada quadro, um passinho.
    c, t0, t1 = cena("Quadro", "O seu jogo funciona do mesmo jeito", "ele dá só um passinho.")
    t_quadro = p("Cada desenho desses se chama quadro", t0)
    t_rapido = p("tão rápido que você nem percebe", t_quadro)
    t_nao = p("o personagem não pula de uma vez", t_rapido)
    t_passinho = p("ele dá só um passinho", t_nao)
    titulo(c, [("O seu ", False), ("jogo", True), (" também", False)], t0 + 0.05, t_quadro - 0.05)
    titulo(c, [("Cada desenho é um ", False), ("quadro", True)], t_quadro, t_nao - 0.05)
    titulo(c, [("Um ", False), ("passinho", True), (" por quadro", False)], t_nao, t1)
    for k in range(4):
        x = 130 + 280 * k
        folha(c, f"Quadro {k + 1}", x, 420, 250, 200, t0 + 0.3 + 0.25 * k, t_nao - 0.05, 0.1 + 0.25 * k)
        rotulo(c, f"Quadro {k + 1}", f"Quadro {k + 1}", x + 125, 700, t_quadro + 0.2 + 0.25 * k, t_nao - 0.05,
               estilo="termo", tam="p", largura=largura_comum(c, ["Quadro 4"], tam="p"))
    trilha(c, "Um atrás do outro", (250, 380), (680, 330), (1100, 380), t_rapido, t_nao - 0.05, n=11)
    painel = Painel(c, t_nao, t1, x0=200, y0=300, s=1.7)
    painel.cenario(t_nao + 0.05, t1)
    painel.personagem(t_nao + 0.05, t1, [(t_nao, *INICIO)] + anda(t_passinho - 0.4, t1 - 0.3, INICIO, (120, 141)))
    rotulo(c, "Passinho", "Um passinho em cada quadro", 610, 980, t_passinho, t1, estilo="acao")
    salvar(c, "quadro")

    # 3. O jogo olha a seta em cada quadro: apertada, um passinho para aquele lado; e solta? Na experiência.
    c, t0, t1 = cena("A seta", "Em cada quadro, o jogo olha a seta", "testar na experiência.")
    t_apert = p("Se ela está apertada", t0)
    t_passo = p("o personagem dá um passinho", t_apert)
    t_solta = p("E quando ela está solta", t_passo)
    t_acha = p("O que você acha", t_solta)
    titulo(c, [("O jogo ", False), ("olha a seta", True)], t0 + 0.05, t_solta - 0.05)
    titulo(c, [("E a seta ", False), ("solta", True), ("?", False)], t_solta, t1)
    painel = Painel(c, t0 + 0.05, t_solta - 0.05, x0=200, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t_solta - 0.05)
    painel.personagem(t0 + 0.1, t_solta - 0.05, [(t0, *INICIO)] + anda(t_passo, t_solta - 0.4, INICIO, (90, 141)))
    sx, sy = setas(c, painel, t0 + 0.1, t_solta - 0.05, apertos=[(t_apert, t_solta - 0.4)])
    anotacao(c, "Apertada", "Apertada: um passinho", (sx, sy), t_apert + 0.2, t_solta - 0.05, estilo="acao",
             centro=(sx + 380, sy - 40))
    tecla(c, "Solta", 450, 380, 300, False, t_solta, t1)
    rotulo(c, "Solta", "Solta", 600, 760, t_solta + 0.2, t1, estilo="termo")
    rotulo(c, "O que acontece", "?", 900, 520, t_acha, t1, estilo="escuro", tam="g")
    zappy_vivo(c, "pensando", 980, 640, 260, t_acha + 0.2, t1)
    salvar(c, "a-seta")

    # 4. Agora você investiga: com a seta apertada e com a seta solta; o Zappy mostra o que testar.
    c, t0, t1 = cena("Investigue", "Agora você vai investigar", "repetir quando quiser.")
    t_inv = p("investigar", t0)
    t_cada = p("o que acontece em cada quadro", t_inv)
    t_apert = p("com a seta apertada", t_cada)
    t_solta = p("e com a seta solta", t_apert)
    t_zappy = p("vai te mostrando", t_solta)
    t_rep = p("você pode repetir", t_zappy)
    titulo(c, [("Hora de ", False), ("investigar", True)], t_inv, t1)
    zappy_vivo(c, "pensando", 100, 430, 320, t_inv + 0.1, t_zappy + 0.25)
    for k in range(3):
        folha(c, f"Cada quadro {k + 1}", 480 + 265 * k, 520, 240, 190, t_cada + 0.2 * k, t_apert - 0.05,
              0.15 + 0.3 * k)
    larg = largura_comum(c, ["Apertada", "Solta"])
    tecla(c, "Apertada", 560, 520, 260, True, t_apert, t1)
    rotulo(c, "Apertada", "Apertada", 690, 860, t_apert + 0.1, t1, estilo="acao", largura=larg)
    tecla(c, "Solta 2", 900, 520, 260, False, t_solta, t1)
    rotulo(c, "Solta 2", "Solta", 1030, 860, t_solta + 0.1, t1, estilo="termo", largura=larg)
    # Entra por baixo do pensando, sem o pulinho: a troca de pose cruza, sem o Zappy sumir.
    _, cabeca = zappy_vivo(c, "falando", 100, 430, 320, t_zappy - 0.1, t1,
                           falas=[(t_zappy, t_rep - 0.1), (t_rep, t1 - 0.2)], pop=False)
    balao_fala(c, "Testar", "Eu te mostro o que testar!", cabeca, t_zappy, t_rep - 0.05, tam=42, maxw=420)
    balao_fala(c, "Repetir", "Pode repetir quando quiser!", cabeca, t_rep, t1, tam=42, maxw=420)
    salvar(c, "investigue")


def a1p4():
    """Farol A1P4: a lembrança da experiência (as setas e o passinho, uma coisa de cada vez) e o "A cada quadro"."""
    c, t0, t1 = cena("Lembra da experiência", "Lembra da experiência da parte anterior", "uma coisa de cada vez!")
    t_olha = p("o jogo olhava a seta", t0)
    t_apert = p("com ela apertada", t_olha)
    t_agora = p("Agora a gente vai pôr no seu jogo", t_apert)
    t_setas = p("as setas", t_agora)
    t_passinho = p("e esse passinho", t_setas)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=200, y0=290, s=1.7)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)] + anda(t_apert + 0.2, t_agora - 0.2, INICIO, (110, 141)))
    sx, sy = setas(c, painel, t_olha, t1, apertos=[(t_apert, t_agora - 0.2)])
    anel(c, "A seta", sx - 22 * 1.7, sy, 95, t_olha + 0.2, t_apert)
    larg = largura_comum(c, ["1. As setas", "2. O passinho"]) + 24
    rotulo(c, "As setas", "1. As setas", 420, 990, t_setas, t1, estilo="termo", largura=larg)
    rotulo(c, "O passinho", "2. O passinho", 820, 990, t_passinho, t1, estilo="acao", largura=larg)
    salvar(c, "lembra-da-experiencia")

    # A voz diz "em todo o quadro" (com o artigo).
    c, t0, t1 = cena("A cada quadro", "Como o jogo olha a seta", "acontece de novo, em todo o quadro.")
    t_dentro = p("o passinho vai dentro do bloco", t0)
    t_tudo = p("tudo que fica dentro dele", t_dentro)
    t_novo = p("acontece de novo", t_tudo)
    titulo(c, [("Em ", False), ("todo quadro", True)], t0 + 0.05, t_dentro - 0.05)
    titulo(c, [("A cada ", False), ("quadro", True)], t_dentro, t1)
    rotulo(c, "Bloco", "A cada quadro do jogo", 640, 400, t_dentro, t1, estilo="codigo", tam="g")
    for k in range(3):
        x = 180 + 330 * k
        folha(c, f"Quadro {k + 1}", x, 520, 280, 220, t0 + 0.2 + 0.3 * k, t1, 0.15 + 0.3 * k)
    for k in range(2):
        x = 180 + 330 * k + 280
        seta(c, f"Depois {k + 1}", (x + 6, 630), (x + 44, 630), t_tudo + 0.2 * k, t1)
    seta(c, "De novo", (1110, 780), (300, 780), t_novo, t1)
    rotulo(c, "De novo", "Acontece de novo", 700, 870, t_novo + 0.3, t1, estilo="acao")
    salvar(c, "a-cada-quadro")


def a1p5():
    """Farol A1P5, parte de experiência, toda em animação: a janela, o passinho que passa da beirada e o jogo
    puxando de volta (o limite da tela), a pergunta e a investigação com o Zappy."""
    # 1. A janela: só se vê o que está dentro dela; o personagem que passa da beirada vai sumindo.
    # A voz começa com "Se você olha por uma janela" (o roteiro de agora diz "Quando").
    c, t0, t1 = cena("A janela", "olha por uma janela", "vai sumindo da sua vista.")
    t_so = p("só vê o que está dentro dela", 0)  # dito debaixo da capa
    t_tela = p("A tela do jogo é igual", t_so)
    t_passa = p("se o personagem passa da beirada", t_tela)
    t_some = p("vai sumindo da sua vista", t_passa)
    titulo(c, [("Uma ", False), ("janela", True)], t0 + 0.05, t_tela - 0.05)
    titulo(c, [("A tela é a ", False), ("janela", True)], t_tela, t1)
    # O jogo atrás da janela, o personagem andando para a direita, e a parede por cima (ela corta o que passa).
    jx, jy, jw, jh = 330, 360, 640, 480
    praia, _ = c.bloco("praia-tropical", jx, jy, jw / 1440, fundo=BRANCO, pad=0)
    c.mostra(praia, t0 + 0.05, t1)
    aid, pw, _ = c.imagem("aventureiro")
    lado = 150
    img = {"id": nid(), "name": "aventureiro", "tag": "image", "assetId": aid,
           "attrs": {"x": "0", "y": "0", "width": str(pw), "height": str(pw)}, "text": "", "children": [],
           "transform": {"x": 0, "y": 0, "rotation": 0, "sx": 1, "sy": 1, "opacity": 100}, "visible": True,
           "locked": False}
    pers = c.grupo("Personagem", jx + 200, jy + 220, [img], op=0, s=lado / pw)
    c.nos.append(pers)
    c.mostra(pers, t0 + 0.1, t1)
    c.trilha(pers, "x", [(t_passa - 0.2, jx + 200, None), (t_some + 0.6, jx + jw - 60, None)])
    parede = "#25503F"
    for nome, x, y, w, h in (("cima", 150, 280, 1000, jy - 280), ("baixo", 150, jy + jh, 1000, 1000 - jy - jh),
                             ("esquerda", 150, jy, jx - 150, jh), ("direita", jx + jw, jy, 1150 - jx - jw, jh)):
        r = c.rect(f"Parede · {nome}", x, y, w, h, parede, op=0)
        c.nos.append(r)
        c.mostra(r, t0 + 0.05, t1)
    moldura_ = c.rect("Janela · moldura", jx - 14, jy - 14, jw + 28, jh + 28, "none", rx=10, stroke="#F6E7C8", sw=14,
                      op=0)
    cruz_v = c.rect("Janela · travessa", jx + jw / 2 - 6, jy, 12, jh, "#F6E7C8", op=0)
    for no in (moldura_, cruz_v):
        c.nos.append(no)
        c.mostra(no, t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 1000, 600, 240, t0 + 0.3, t1)
    rotulo(c, "Some", "Vai sumindo", 1000, 330, t_some, t1, estilo="escuro")
    salvar(c, "a-janela")

    # 2. O limite da tela: o passinho leva além da beirada; o jogo confere e puxa de volta para dentro.
    c, t0, t1 = cena("O limite", "Para ele não sumir", "Isso é o limite da tela.")
    t_mais = p("mais uma coisa em cada quadro", t0)
    t_passinho = p("O personagem dá o passinho", t_mais)
    t_confere = p("o jogo confere se ele passou da beirada", t_passinho)
    t_puxa = p("puxa ele de volta para dentro", t_confere)
    t_limite = p("Isso é o limite da tela", t_puxa)
    titulo(c, [("Primeiro, o ", False), ("passinho", True)], t0 + 0.05, t_confere - 0.05)
    titulo(c, [("Depois, ", False), ("confere", True)], t_confere, t_limite - 0.05)
    titulo(c, [("O ", False), ("limite", True), (" da tela", False)], t_limite, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=180, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("barco", "farol"))  # o personagem passaria por cima do farol
    fora, dentro = (440, 141), (416, 141)
    painel.personagem(t0 + 0.1, t1, [(t0, 340, 141)] + anda(t_passinho, t_confere - 0.3, (340, 141), fora)
                      + [(t_puxa, *fora), (t_puxa + 0.5, *dentro)])
    bx0, by0 = painel.ponto(480, 0)
    _, by1 = painel.ponto(480, 360)
    beirada = c.rect("Beirada", bx0 - 4, by0, 8, by1 - by0, "#E5484D", op=0)
    c.nos.append(beirada)
    c.mostra(beirada, t_confere, t1)
    px, py = painel.ponto(fora[0] + 50, fora[1] - 10)
    selo(c, "Passou", px + 30, py - 40, t_confere + 0.3, t_puxa, ok=False)
    seta(c, "De volta", (px + 40, py + 120), (px - 120, py + 120), t_puxa, t1)
    selo(c, "Dentro", px - 60, py - 40, t_puxa + 0.6, t1)
    rotulo(c, "Cada quadro", "Em cada quadro", 640, 990, t_mais, t_limite - 0.05, estilo="termo")
    rotulo(c, "Limite", "Limite da tela", 640, 990, t_limite, t1, estilo="acao")
    salvar(c, "o-limite")

    # 3. A pergunta e a investigação: com e sem o limite; o Zappy mostra o que testar.
    c, t0, t1 = cena("Investigue", "O que você acha que acontece", "repetir quando quiser.")
    t_inv = p("investigar", t0)
    t_sem = p("com e sem o limite", t_inv)
    t_zappy = p("vai te mostrando", t_sem)
    t_rep = p("você pode repetir", t_zappy)
    titulo(c, [("O que ", False), ("acontece", True), ("?", False)], t0 + 0.05, t_inv - 0.05)
    titulo(c, [("Hora de ", False), ("investigar", True)], t_inv, t1)
    t_testar = p("Isso você vai testar", t0)
    t_beirada = p("na beirada da tela", t_inv)
    rotulo(c, "Pergunta", "?", 760, 560, t0 + 0.2, t_inv - 0.05, estilo="escuro", tam="g")
    zappy_vivo(c, "pensando", 100, 430, 320, t0 + 0.3, t_zappy + 0.25)
    rotulo(c, "Testar", "Você vai testar", 760, 760, t_testar, t_inv - 0.05, estilo="acao")
    rotulo(c, "Beirada", "Na beirada da tela", 780, 640, t_beirada, t_sem - 0.05, estilo="termo", tam="g")
    larg = largura_comum(c, ["Sem limite", "Com limite"])
    icone(c, "Sem limite", 560, 520, 260, "#FFFFFF", "#B9C6D9", "aventureiro", 190, t_sem, t1)
    rotulo(c, "Sem limite", "Sem limite", 690, 860, t_sem + 0.1, t1, estilo="termo", largura=larg)
    # Cartão branco: o verde da reação sumia no fundo verde do curso.
    icone(c, "Com limite", 900, 520, 260, "#FFFFFF", "#B9C6D9", "aventureiro", 190, t_sem + 0.5, t1)
    rotulo(c, "Com limite", "Com limite", 1030, 860, t_sem + 0.6, t1, estilo="reacao", largura=larg)
    # Entra por baixo do pensando, sem o pulinho: a troca de pose cruza, sem o Zappy sumir.
    _, cabeca = zappy_vivo(c, "falando", 100, 430, 320, t_zappy - 0.1, t1,
                           falas=[(t_zappy, t_rep - 0.1), (t_rep, t1 - 0.2)], pop=False)
    balao_fala(c, "Testar", "Eu te mostro o que testar!", cabeca, t_zappy, t_rep - 0.05, tam=42, maxw=420)
    balao_fala(c, "Repetir", "Pode repetir quando quiser!", cabeca, t_rep, t1, tam=42, maxw=420)
    salvar(c, "investigue")


def a1p6():
    """Farol A1P6: a lembrança do limite da tela (depois de cada passinho, o jogo puxava de volta)."""
    c, t0, t1 = cena("Lembra do limite", "Lembra da experiência da parte anterior", "esse limite no seu jogo!")
    t_puxa = p("o jogo puxava ele de volta para dentro", t0)
    t_agora = p("Agora a gente vai pôr esse limite", t_puxa)
    titulo(c, [("Lembra do ", False), ("limite", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=180, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("barco", "farol"))  # o personagem passaria por cima do farol
    fora, dentro = (440, 141), (416, 141)
    painel.personagem(t0 + 0.1, t1, [(t0, 340, 141)] + anda(t0 + 0.4, t_puxa - 0.2, (340, 141), fora)
                      + [(t_puxa, *fora), (t_puxa + 0.5, *dentro)])
    bx0, by0 = painel.ponto(480, 0)
    _, by1 = painel.ponto(480, 360)
    beirada = c.rect("Beirada", bx0 - 4, by0, 8, by1 - by0, "#E5484D", op=0)
    c.nos.append(beirada)
    c.mostra(beirada, t0 + 0.3, t1)
    px, py = painel.ponto(fora[0] + 50, fora[1] - 10)
    seta(c, "De volta", (px + 40, py + 120), (px - 120, py + 120), t_puxa, t1)
    rotulo(c, "Limite", "Limite da tela", 640, 990, t_agora, t1, estilo="acao")
    salvar(c, "lembra-do-limite")


# ── Aula 2: a chave, a variável temChave e o aviso ─────────────────────────────────────────────────────────
# Embaixo da chave e encostando nela (o personagem de 64 px sobe pela coluna da chave).
EMBAIXO = (195, 141)
NA_CHAVE = (195, 56)
AVISO_1 = "Encontre a chave e vá ao farol"
AVISO_2 = "Você pegou a chave! Agora vá ao farol."


def ate_a_chave(t0, t1):
    """O caminho do começo até encostar na chave: anda para a direita e depois sobe."""
    meio = t0 + (t1 - t0) * 0.62
    return [(t0, *INICIO)] + anda(t0, meio, INICIO, EMBAIXO)[1:] + anda(meio, t1, EMBAIXO, NA_CHAVE)[1:]


def chave(painel, t0, t1, t_pega=None, raio=True):
    """A chave no chão do jogo; em t_pega ela sai da partida (sobe, cresce e some), com os raios no lugar dela."""
    c = painel.c
    arq, x, y, w = "chave-dourada", *CHAVE, 32
    g = painel.figura("Chave", arq, x, y, w, None, None)
    fim = t_pega + 0.4 if t_pega else t1
    c.trilha(g, "opacity", [(t0 - 0.01, 0, None), (t0, 0, None), (t0 + 0.28, 100, None)]
             + ([(t_pega + 0.1, 100, None), (fim, 0, None)] if t_pega else [(t1 - 0.28, 100, None), (t1, 0, None)]))
    if t_pega:
        e = g["transform"]["sx"]
        gx, gy = g["transform"]["x"], g["transform"]["y"]
        lado = 32 * painel.s * painel.amplia
        for prop, a, b in (("sx", e, 1.6 * e), ("sy", e, 1.6 * e), ("y", gy, gy - 70),
                           ("x", gx, gx - lado * 0.3)):
            c.trilha(g, prop, [(t_pega, a, SUAVE), (t_pega + 0.4, b, None)])
        if raio:
            raios(c, "Pegou", *painel.ponto(x + 16, y + 16), 54, t_pega, min(t1, t_pega + 1.6))
    return g


def temchave(c, cx, cy, valores, t0, t1, w=520):
    """A variável temChave desenhada (aba laranja com o nome, o valor dentro). valores = [(t, texto), ...]."""
    return valor_em(variavel(c, "Código · temChave", "temChave", cx, cy, [], w=w, t0=t0, t1=t1, cor_nome=TINTA),
                    cx, cy, valores, t1)


def valor_em(caixa, cx, cy, valores, t1, tam=64):
    """Os valores dentro da caixa de uma variável, cada um no seu tempo; o último sai um pouco antes da caixa (no
    último quadro, o texto não fica sobrando sem a caixa atrás)."""
    c_ = CENA_ATUAL[0]
    for k, (t, texto) in enumerate(valores):
        fim = valores[k + 1][0] if k + 1 < len(valores) else t1 - 0.12
        v = c_.texto(f"{caixa['name']} · valor {k + 1}", texto, cx, cy + tam * 0.34, tam, TINTA, ancora="middle", op=0)
        c_.nos.append(v)
        c_.mostra(v, t, fim, pop=True)
    return caixa


def papelzinho(c, x, y, t0, t1, linhas, t_linhas, w=440, h=300, vai=None):
    """O recado num papelzinho amarelo, um pouco torto, com as linhas aparecendo uma a uma (como quem escreve).
    Entra com o pulinho; vai=(t, x, y, escala) o leva para outro lugar, menor."""
    filhos = [c.rect("degrau", 0, 10, w, h, AMARELO_DEGRAU, rx=18), c.rect("fundo", 0, 0, w, h, AMARELO, rx=18)]
    g = c.grupo("Papelzinho", x, y, filhos, op=0)
    g["transform"]["rotation"] = -4
    c.nos.append(g)
    c.mostra(g, t0, t1)
    escala = [(t0, 0.6, SUAVE), (t0 + 0.28, 1.08, VAIVEM), (t0 + 0.42, 1.0, None)]
    if vai:
        tv, vx, vy, vs = vai
        escala += [(tv, 1.0, SUAVE), (tv + 0.5, vs, None)]
        c.trilha(g, "x", [(tv, x, SUAVE), (tv + 0.5, vx, None)])
        c.trilha(g, "y", [(tv, y, SUAVE), (tv + 0.5, vy, None)])
    for prop in ("sx", "sy"):
        c.trilha(g, prop, escala)
    for k, (texto, t) in enumerate(zip(linhas, t_linhas)):
        tx = c.texto("texto", texto, 48, 120 + 78 * k, 52, TINTA, familia="Nunito", peso=800, op=0)
        filhos.append(tx)
        c.trilha(tx, "opacity", [(t - 0.01, 0, None), (t, 0, None), (t + 0.25, 100, None)])
    return g


def a2p1():
    """Farol A2P1, parte de experiência, toda em animação: a porta do farol que só abre com a chave, a variável
    (um lugar com nome), o recado no papelzinho, temChave com verdadeiro e falso, a pergunta (a chave sumiu: o jogo
    guardou?) e a investigação com o Zappy."""
    # 1. O personagem já anda; a porta do farol só abre com a chave; o jogo precisa lembrar.
    c, t0, t1 = cena("A porta do farol", "O seu personagem já anda", "já pegou a chave.")
    # "Já anda" e "pense na porta do farol" são ditos debaixo da capa: a cena abre com a porta.
    t_porta = t0
    t_so = p("ela só vai abrir para quem tiver a chave", 0)
    t_lembrar = p("o jogo precisa lembrar", t_so)
    titulo(c, [("A porta do ", False), ("farol", True)], t0 + 0.05, t_lembrar - 0.05)
    titulo(c, [("O jogo precisa ", False), ("lembrar", True)], t_lembrar, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    chave(painel, t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    porta = painel.ponto(404, 172)
    anel(c, "A porta", *porta, 62, t_porta + 0.2, t_so)
    k = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16)
    anel(c, "A chave", *k, 50, t_so + 0.1, t1)
    trilha(c, "Da chave à porta", k, ((k[0] + porta[0]) / 2, k[1] - 70), porta, t_so + 0.4, t1, n=8)
    zappy_vivo(c, "pensando", 1010, 600, 260, t_lembrar, t1)
    rotulo(c, "Já pegou", "Já pegou?", 1140, 470, t_lembrar + 0.3, t1, estilo="escuro")
    salvar(c, "a-porta-do-farol")

    # 2. A variável: um lugar com nome onde o jogo guarda uma informação.
    c, t0, t1 = cena("A variável", "Para lembrar uma coisa", "guarda uma informação.")
    t_var = p("o jogo usa uma variável", t0)
    t_lugar = p("um lugar com nome", t_var)
    t_guarda = p("onde o jogo guarda uma informação", t_lugar)
    titulo(c, [("Para ", False), ("lembrar", True)], t0 + 0.05, t_var - 0.05)
    titulo(c, [("Uma ", False), ("variável", True)], t_var, t1)
    zappy_vivo(c, "pensando", 110, 470, 300, t0 + 0.1, t1)
    valor_em(variavel(c, "Código · Variável", "nome", 760, 600, [], w=480, t0=t_lugar, t1=t1, cor_nome=TINTA),
             760, 600, [(t_guarda + 0.2, "sim")], t1)
    anotacao(c, "Nome", "Nome", (600, 455), t_lugar + 0.4, t1, lado="cima", dist=0, estilo="termo",
             centro=(1080, 400))
    anotacao(c, "Informação", "Informação", (860, 620), t_guarda + 0.4, t1, estilo="acao", centro=(1080, 860))
    salvar(c, "a-variavel")

    # 3. O recado no papelzinho (o meme do roteiro): o Zappy anota para não esquecer; a variável é igual.
    c, t0, t1 = cena("O papelzinho", "Sabe quando você anota um recado", "olha de novo quando precisar.")
    t_anota = p("anota um recado num papelzinho", t0)
    t_esq = p("para não esquecer", t_anota)
    t_como = p("A variável é como esse papelzinho", t_esq)
    t_escreve = p("o jogo escreve ali", t_como)
    t_olha = p("olha de novo quando precisar", t_escreve)
    titulo(c, [("Um recado no ", False), ("papel", True)], t0 + 0.05, t_como - 0.05)
    titulo(c, [("Como um ", False), ("papelzinho", True)], t_como, t1)
    zappy_vivo(c, "pensando", 110, 470, 300, t0 + 0.1, t1)
    # O papel vai para o lado e a variável chega ao lado dele: são a mesma ideia.
    papelzinho(c, 560, 470, t_anota, t1, ["Não esquecer:", "A chave!"], [t_anota + 0.5, t_esq],
               vai=(t_como, 430, 520, 0.68))
    raios(c, "Recado", 780, 620, 250, t_esq + 0.3, t_como - 0.1)
    seta(c, "É igual", (780, 640), (850, 640), t_como + 0.5, t1)
    valor_em(variavel(c, "Código · Recado", "recado", 1060, 650, [], w=400, t0=t_como + 0.4, t1=t1, cor_nome=TINTA),
             1060, 650, [(t_escreve + 0.1, "a chave!")], t1)
    moldura(c, "Olha de novo", 850, 565, 1270, 735, t_olha + 0.1, t1)
    salvar(c, "o-papelzinho")

    # 4. temChave: o nome é uma pergunta; verdadeiro quer dizer sim e falso quer dizer não.
    c, t0, t1 = cena("temChave", "No seu jogo, essa variável", "ou falso, que quer dizer não.")
    t_chama = p("vai se chamar tem chave", t0)  # a transcrição separa o nome
    t_perg = p("O nome é uma pergunta", t_chama)
    t_verd = p("verdadeiro, que quer dizer sim", t_perg)
    t_falso = p("ou falso, que quer dizer não", t_verd)
    titulo(c, [("No seu ", False), ("jogo", True)], t0 + 0.05, t_chama - 0.05)
    titulo(c, [("A variável ", False), ("temChave", True)], t_chama, t1)
    # A caixa à esquerda; à direita, o personagem perguntando "tem chave?": com a chave na mão no verdadeiro (sim),
    # sem ela no falso (não).
    temchave(c, 520, 540, [(t_perg + 0.3, "?"), (t_verd, "verdadeiro"), (t_falso, "falso")], t_chama, t1, w=520)
    icone(c, "Personagem", 900, 410, 320, "#FFFFFF", "#B9C6D9", "aventureiro", 240, t_perg, t1)
    rotulo(c, "Tem chave", "Tem chave?", 1060, 316, t_perg + 0.3, t1, estilo="escuro", tam="g")
    # "O personagem tem chave?": o anel no personagem; "a resposta fica guardada": o anel na caixa.
    t_pers = p("o personagem tem chave", t_perg)
    t_resp = p("A resposta fica guardada", t_pers)
    anel(c, "O personagem", 1060, 570, 190, t_pers, t_resp - 0.1)
    moldura(c, "A resposta", 250, 455, 790, 625, t_resp, t_verd - 0.05)
    aid, pw, ph = c.imagem("chave-dourada")
    img = {"id": nid(), "name": "chave-dourada", "tag": "image", "assetId": aid,
           "attrs": {"x": "0", "y": "0", "width": str(pw), "height": str(ph)}, "text": "", "children": [],
           "transform": {"x": 0, "y": 0, "rotation": 0, "sx": 1, "sy": 1, "opacity": 100}, "visible": True,
           "locked": False}
    na_mao = c.grupo("Chave na mão", 1110, 590, [img], op=0, s=110 / pw)
    c.nos.append(na_mao)
    c.mostra(na_mao, t_verd + 0.2, t_falso, pop=True)
    selo(c, "Com chave", 1180, 430, t_verd + 0.3, t_falso, ok=True)
    selo(c, "Sem chave", 1180, 430, t_falso + 0.2, t1, ok=False)
    larg = largura_comum(c, ["Sim", "Não"], tam="g")
    selo(c, "Sim", 470 - larg / 2 - 64, 860, t_verd + 0.2, t1, ok=True)
    rotulo(c, "Sim", "Sim", 470, 860, t_verd + 0.1, t1, estilo="reacao", tam="g", largura=larg)
    selo(c, "Não", 880 - larg / 2 - 64, 860, t_falso + 0.2, t1, ok=False)
    rotulo(c, "Não", "Não", 880, 860, t_falso + 0.1, t1, estilo="termo", tam="g", largura=larg)
    salvar(c, "temchave")

    # 5. A pergunta (a fala do Dedé no kids): a chave sumiu do chão; o jogo guardou? Isso você vai testar.
    c, t0, t1 = cena("A chave sumiu", "Mas, se a chave some do chão", "testar na experiência.", colar=True)
    t_some = p("se a chave some do chão", t0)
    t_guardou = p("o jogo guardou", t_some)
    t_acha = p("O que você acha", t_guardou)
    t_testar = p("Isso você vai testar", t_acha)
    titulo(c, [("A chave ", False), ("sumiu", True)], t0 + 0.05, t_guardou - 0.05)
    titulo(c, [("O jogo ", False), ("guardou", True), ("?", False)], t_guardou, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=130, y0=320, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    t_pega = t_some + 0.9
    chave(painel, t0 + 0.1, t1, t_pega=t_pega)
    painel.personagem(t0 + 0.1, t1, ate_a_chave(t0 + 0.3, t_pega))
    temchave(c, 1050, 520, [(t_guardou + 0.3, "?")], t_guardou, t1, w=380)
    rotulo(c, "Você acha", "O que você acha?", 1050, 760, t_acha, t_testar - 0.05, estilo="escuro")
    rotulo(c, "Testar", "Você vai testar", 1050, 760, t_testar, t1, estilo="acao")
    salvar(c, "a-chave-sumiu")

    # 6. Agora você investiga: quando o jogo guarda e quando ele esquece; o Zappy mostra o que testar.
    c, t0, t1 = cena("Investigue", "Agora você vai investigar", "repetir quando quiser.")
    t_inv = p("investigar", t0)
    t_guarda = p("quando o jogo guarda", t_inv)
    t_esquece = p("e quando ele esquece", t_guarda)
    t_zappy = p("te mostrando o que testar", t_esquece)
    t_rep = p("você pode repetir", t_zappy)
    titulo(c, [("Hora de ", False), ("investigar", True)], t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 100, 430, 320, t0 + 0.1, t_zappy + 0.25)
    larg = largura_comum(c, ["Guarda", "Esquece"])
    icone(c, "Guarda", 560, 520, 260, "#FFFFFF", "#B9C6D9", "chave-dourada", 170, t_guarda, t1)
    selo(c, "Guarda", 800, 530, t_guarda + 0.3, t1, ok=True, r=38)
    rotulo(c, "Guarda", "Guarda", 690, 860, t_guarda + 0.1, t1, estilo="reacao", largura=larg)
    icone(c, "Esquece", 900, 520, 260, "#FFFFFF", "#B9C6D9", "chave-dourada", 170, t_esquece, t1)
    rotulo(c, "Esquece?", "?", 1140, 530, t_esquece + 0.3, t1, estilo="escuro", tam="p")
    rotulo(c, "Esquece", "Esquece", 1030, 860, t_esquece + 0.1, t1, estilo="termo", largura=larg)
    # Entra por baixo do pensando, sem o pulinho: a troca de pose cruza, sem o Zappy sumir.
    _, cabeca = zappy_vivo(c, "falando", 100, 430, 320, t_zappy - 0.1, t1,
                           falas=[(t_zappy, t_rep - 0.1), (t_rep, t1 - 0.2)], pop=False)
    balao_fala(c, "Testar", "Eu te mostro o que testar!", cabeca, t_zappy, t_rep - 0.05, tam=42, maxw=420)
    balao_fala(c, "Repetir", "Pode repetir quando quiser!", cabeca, t_rep, t1, tam=42, maxw=420)
    salvar(c, "investigue")


def recorte(c, arq, x, y, escala, t0, t1, pop=True):
    """Um recorte da gravação (o bloco de verdade) no cartão da cor do Estúdio, com o canto em (x, y). Devolve a
    função que leva um ponto do recorte (px do vídeo, a partir do canto do recorte) para a cena."""
    g, _ = c.bloco(arq, x, y, escala)
    c.mostra(g, t0, t1, pop=pop)
    return lambda px, py: (x + px * escala, y + py * escala)


def moldura_no(c, nome, em, x0, y0, x1, y1, t0, t1=None, folga=8):
    """A moldura amarela num pedaço do recorte (coordenadas do recorte, levadas pela função `em`)."""
    a, b = em(x0, y0)
    d, e = em(x1, y1)
    return moldura(c, nome, a - folga, b - folga, d + folga, e + folga, t0, t1)


def a2p2():
    """Farol A2P2: a lembrança da experiência (a chave saía do chão), o evento e a área Quando acontecer, o sprite,
    o que vai dentro do encontro, o Destruir o sprite e a chave que só sai desta partida."""
    # 1. Lembra da experiência: ali, a chave saía do chão; agora no seu jogo.
    c, t0, t1 = cena("Lembra da experiência", "Lembra da experiência da parte anterior", "fazer isso no seu jogo!")
    t_sai = p("a chave saía do chão", t0)
    t_agora = p("Agora a gente vai fazer isso", t_sai)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    t_pega = t_sai + 0.8
    chave(painel, t0 + 0.1, t1, t_pega=t_pega)
    painel.personagem(t0 + 0.1, t1, ate_a_chave(t0 + 0.3, t_pega))
    rotulo(c, "Saiu do chão", "Saiu do chão!", 1110, 470, t_pega + 0.2, t1, estilo="reacao")
    zappy_vivo(c, "celebrando", 1000, 600, 260, t_agora, t1)
    salvar(c, "lembra-da-experiencia")

    # 2. O encontro é um evento; os blocos de evento ficam na área Quando acontecer.
    c, t0, t1 = cena("O evento", "Uma coisa que acontece no jogo", "chamada Quando acontecer.")
    t_enc = p("como esse encontro", t0)
    t_ev = p("se chama evento", t_enc)
    t_area = p("Os blocos de evento ficam", t_ev)
    t_qa = p("chamada Quando acontecer", t_area)
    titulo(c, [("Algo que ", False), ("acontece", True)], t0 + 0.05, t_ev - 0.05)
    titulo(c, [("Um ", False), ("evento", True)], t_ev, t_area - 0.05)
    titulo(c, [("Uma área ", False), ("própria", True)], t_area, t1)
    fim_jogo = t_area - 0.05
    painel = Painel(c, t0 + 0.05, fim_jogo, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, fim_jogo, sem=("chave",))
    t_toca = t_enc + 1.0
    chave(painel, t0 + 0.1, fim_jogo)
    painel.personagem(t0 + 0.1, fim_jogo, ate_a_chave(t0 + 0.3, t_toca))
    toque = painel.ponto(CHAVE[0] + 4, CHAVE[1] + 24)
    raios(c, "O encontro", *toque, 70, t_toca, fim_jogo)
    anotacao(c, "Evento", "Evento", toque, t_ev + 0.1, fim_jogo, estilo="acao", centro=(1120, 470))
    em = recorte(c, "area-quando-acontecer", 300, 470, 1.6, t_area, t1)
    moldura_no(c, "Quando acontecer", em, 0, 0, 410, 60, t_qa, t1)
    rotulo(c, "Área", "Quando acontecer", 628, 860, t_qa + 0.2, t1, estilo="acao")
    salvar(c, "o-evento")

    # 3. Sprite é cada objeto do jogo que você pode programar.
    c, t0, t1 = cena("Sprite", "Lembra? Sprite é cada objeto", "que você pode programar.")
    titulo(c, [("Cada objeto é um ", False), ("sprite", True)], t0 + 0.05, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    for k, (x, y, r) in enumerate(((INICIO[0] + 32, INICIO[1] + 32, 75), (CHAVE[0] + 16, CHAVE[1] + 16, 52),
                                   (404, 120, 120), (436, 284, 82))):
        anel(c, f"Sprite {k + 1}", *painel.ponto(x, y), r, t0 + 0.4 + 0.45 * k, t1, pulsos=1)
    salvar(c, "sprite")

    # 4. Tudo o que vai dentro do encontro acontece quando o personagem encosta na chave.
    c, t0, t1 = cena("Dentro do encontro", "Tudo o que você colocar dentro dele", "personagem encostar na chave.",
                     atraso=0.7)
    t_quando = p("vai acontecer quando", t0)
    titulo(c, [("Dentro do ", False), ("encontro", True)], t0 + 0.05, t1)
    em = recorte(c, "area-encontro", 110, 280, 1.25, t0 + 0.05, t1)
    moldura_no(c, "Fazer", em, 92, 128, 744, 196, t0 + 0.4, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=800, y0=690, s=0.9)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    t_toca = t1 - 0.6
    chave(painel, t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)] + ate_a_chave(t_quando, t_toca)[1:])
    raios(c, "O encontro", *painel.ponto(CHAVE[0] + 4, CHAVE[1] + 24), 40, t_toca, t1)
    a, b = em(420, 196)
    seta(c, "Acontece", (a, b + 30), (a + 160, 690 - 24), t_quando, t1)
    salvar(c, "dentro-do-encontro")

    # 5. Destruir o sprite: tirar a chave da partida.
    c, t0, t1 = cena("Destruir o sprite", "O bloco que faz isso se chama", "tirar a chave da partida.", atraso=1.1)
    t_tirar = p("tirar a chave da partida", t0)
    titulo(c, [("Destruir o ", False), ("sprite", True)], t0 + 0.05, t_tirar - 0.05)
    titulo(c, [("Tirar da ", False), ("partida", True)], t_tirar, t1)
    em = recorte(c, "area-destruir", 110, 280, 1.25, t0 + 0.05, t1)
    moldura_no(c, "Destruir", em, 92, 136, 366, 204, t0 + 0.6, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=800, y0=690, s=0.9)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    chave(painel, t0 + 0.1, t1, t_pega=t_tirar + 0.3)
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_CHAVE)])
    salvar(c, "destruir-o-sprite")

    # 6. A chave some para sempre? Não: só sai desta partida.
    c, t0, t1 = cena("Só desta partida", "A chave some para sempre", "ela só sai desta partida.")
    t_nao = p("Não, ela só sai desta partida", t0)
    titulo(c, [("Some para ", False), ("sempre", True), ("?", False)], t0 + 0.05, t_nao - 0.05)
    titulo(c, [("Só desta ", False), ("partida", True)], t_nao, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_CHAVE)])
    cx, cy = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16)
    r = 32 * painel.s * painel.amplia / 2 + 6
    vaga = c.rect("Onde a chave estava", cx - r, cy - r, 2 * r, 2 * r, "none", rx=r, stroke=BRANCO, sw=6, op=0)
    vaga["attrs"]["stroke-dasharray"] = "12 9"
    c.nos.append(vaga)
    c.mostra(vaga, t0 + 0.2, t1)
    zappy_vivo(c, "pensando", 1010, 600, 260, t0 + 0.2, t_nao - 0.05)
    rotulo(c, "Para sempre", "?", 1140, 470, t0 + 0.4, t_nao - 0.05, estilo="escuro", tam="g")
    rotulo(c, "Desta partida", "Só desta partida", 1110, 560, t_nao + 0.1, t1, estilo="acao")
    salvar(c, "so-desta-partida")


def a2p3():
    """Farol A2P3: a lembrança da experiência (pegar e guardar eram coisas diferentes), os dois passos de temChave,
    o 0 que vira verdadeiro ou falso, o segundo passo no encontro e por que temChave não aparece no jogo."""
    # 1. Lembra da experiência: a chave saía do chão sem o jogo guardar; pegar e guardar eram coisas diferentes.
    # Começa depois do Expandir (4,5 s), que a criança vê acontecer na tela logo depois da capa.
    c, t0, t1 = cena("Pegar e guardar", "a chave podia sair do chão", "a lembrar da chave!", desde=5.6)
    t_dif = p("pegar e guardar eram coisas diferentes", t0)
    t_seu = p("O seu jogo está assim agora", t_dif)
    t_ensinar = p("Agora a gente vai ensinar", t_seu)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_dif - 0.05)
    titulo(c, [("Pegar não é ", False), ("guardar", True)], t_dif, t_ensinar - 0.05)
    titulo(c, [("Lembrar da ", False), ("chave", True)], t_ensinar, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.4)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    t_pega = t0 + 1.6
    chave(painel, t0 + 0.1, t1, t_pega=t_pega)
    painel.personagem(t0 + 0.1, t1, ate_a_chave(t0 + 0.2, t_pega))
    temchave(c, 1065, 420, [(t0 + 0.2, "falso")], t0 + 0.1, t1, w=380)
    larg = largura_comum(c, ["Pegou", "Guardou"])
    selo(c, "Pegou", 1065 - larg / 2 - 60, 680, t_dif + 0.1, t1, ok=True)
    rotulo(c, "Pegou", "Pegou", 1065, 680, t_dif, t1, estilo="reacao", largura=larg)
    selo(c, "Guardou", 1065 - larg / 2 - 60, 820, t_dif + 0.6, t1, ok=False)
    rotulo(c, "Guardou", "Guardou", 1065, 820, t_dif + 0.5, t1, estilo="termo", largura=larg)
    # "O seu jogo está assim agora": o jogo é o seu; "não guarda em lugar nenhum": a moldura no falso que ficou.
    t_ng = p("mas o jogo não guarda", t_seu)
    rotulo(c, "Seu jogo", "O seu jogo", 486, 950, t_seu, t1, estilo="escuro")
    moldura(c, "Não guardou", 865, 336, 1265, 510, t_ng, t_ensinar - 0.05)
    anel(c, "Lembrar", 1065, 442, 150, t_ensinar + 0.2, t1)
    salvar(c, "pegar-e-guardar")

    # 2. Dois passos: criar temChave começando em falso; o encontro guarda verdadeiro nela.
    c, t0, t1 = cena("Dois passos", "São dois passos", "guardar verdadeiro nela.")
    t_um = p("Primeiro, você cria", t0)
    t_dois = p("Depois, faz o encontro", t_um)
    t_verd = p("guardar verdadeiro nela", t_dois)
    titulo(c, [("Dois ", False), ("passos", True)], t0 + 0.05, t1)
    for k, (t, arq, y, rot) in enumerate(((t_um, "criar-temchave-falso", 380, "Começa em falso"),
                                          (t_dois, "alterar-temchave", 680, "No encontro: verdadeiro"))):
        selo_n = c.grupo(f"Passo {k + 1}", 170, y + 48, [
            c.rect("degrau", -44, -38, 88, 88, AMARELO_DEGRAU, rx=44), c.rect("disco", -44, -44, 88, 88, AMARELO, rx=44),
            c.texto("texto", str(k + 1), 0, 20, 56, TINTA, ancora="middle")])
        c.nos.append(selo_n)
        c.mostra(selo_n, t, t1, pop=True)
        recorte(c, arq, 270, y, 1.45, t + 0.15, t1)
        rotulo(c, f"Passo {k + 1}", rot, 640, y + 190, t + 0.5, t1, estilo="acao" if k else "termo")
    trilha(c, "Um depois do outro", (170, 470), (130, 590), (170, 690), t_dois - 0.2, t1, n=6)
    moldura(c, "Verdadeiro", 270 + 340 * 1.45 - 8, 680 - 8, 270 + 522 * 1.45 + 8, 680 + 70 * 1.45 + 8, t_verd, t1)
    salvar(c, "dois-passos")

    # 3. temChave não guarda número: o 0 vai ser trocado por verdadeiro ou falso.
    c, t0, t1 = cena("Sem número", "Só que tem chave não guarda número", "esse 0 vai ser trocado.", atraso=0.7)
    t_vf = p("ela guarda verdadeiro ou falso", t0)
    t_troca = p("esse 0 vai ser trocado", t_vf)
    titulo(c, [("Número ", False), ("não", True)], t0 + 0.05, t_vf - 0.05)
    titulo(c, [("Verdadeiro ou ", False), ("falso", True)], t_vf, t1)
    em = recorte(c, "criar-temchave-0", 150, 380, 1.9, t0 + 0.05, t1)
    a, b = em(395, 32)
    selo(c, "Zero", a, b - 100, t0 + 0.5, t1, ok=False)
    moldura_no(c, "O zero", em, 362, 6, 430, 58, t_troca, t1)
    larg = largura_comum(c, ["verdadeiro", "falso"], estilo="codigo")
    for k, (texto, x) in enumerate((("verdadeiro", 420), ("falso", 820))):
        rotulo(c, f"Código · {texto}", texto, x, 760, t_vf + 0.3 + 0.4 * k, t1, estilo="codigo", largura=larg)
        selo(c, f"Pode {texto}", x + larg / 2 + 10, 700, t_vf + 0.5 + 0.4 * k, t1, ok=True, r=34)
    salvar(c, "sem-numero")

    # 4. O segundo passo: no encontro, o jogo guarda verdadeiro em temChave; o bloco vai logo abaixo de Destruir.
    c, t0, t1 = cena("Segundo passo", "Agora o segundo passo", "logo abaixo de Destruir o sprite.")
    t_enc = p("Quando o personagem encostar na chave", t0)
    t_guarda = p("o jogo precisa guardar verdadeiro", t_enc)
    t_bloco = p("o próximo bloco vai dentro do encontro", t_guarda)
    t_abaixo = p("logo abaixo de Destruir o sprite", t_bloco)
    titulo(c, [("Segundo ", False), ("passo", True)], t0 + 0.05, t_bloco - 0.05)
    titulo(c, [("Dentro do ", False), ("encontro", True)], t_bloco, t1)
    fim_jogo = t_bloco - 0.05
    painel = Painel(c, t0 + 0.05, fim_jogo, x0=150, y0=300, s=1.4)
    painel.cenario(t0 + 0.1, fim_jogo, sem=("chave",))
    t_pega = t_enc + 1.4
    chave(painel, t0 + 0.1, fim_jogo, t_pega=t_pega)
    painel.personagem(t0 + 0.1, fim_jogo, ate_a_chave(t_enc, t_pega))
    temchave(c, 1065, 520, [(t0 + 0.2, "falso"), (t_guarda + 0.4, "verdadeiro")], t0 + 0.1, fim_jogo, w=390)
    em = recorte(c, "area-destruir", 110, 290, 1.3, t_bloco, t1)
    moldura_no(c, "Destruir", em, 94, 132, 370, 200, t_bloco + 0.3, t_abaixo - 0.05)
    moldura_no(c, "Logo abaixo", em, 94, 204, 744, 250, t_abaixo, t1)
    a, b = em(560, 228)
    anotacao(c, "Aqui", "Aqui", (a, b), t_abaixo + 0.2, t1, estilo="acao", centro=(a + 60, b + 190))
    salvar(c, "segundo-passo")

    # 5. Como eu vejo se o jogo guardou? temChave não aparece na tela; quem usa é a porta do farol, na próxima aula.
    c, t0, t1 = cena("Não aparece", "Como eu vejo se o jogo guardou", "na próxima aula.")
    t_nao = p("você não vê tem chave", t0)
    t_porta = p("é a porta do farol", t_nao)
    t_prox = p("na próxima aula", t_porta)
    titulo(c, [("Como eu ", False), ("vejo", True), ("?", False)], t0 + 0.05, t_nao - 0.05)
    titulo(c, [("Não aparece na ", False), ("tela", True)], t_nao, t_porta - 0.05)
    titulo(c, [("Quem usa é a ", False), ("porta", True)], t_porta, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.4)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_CHAVE)])
    temchave(c, 1065, 470, [(t0 + 0.3, "verdadeiro")], t0 + 0.2, t1, w=390)
    rotulo(c, "Fora do jogo", "Fora da tela", 1065, 690, t_nao + 0.2, t_porta - 0.05, estilo="escuro")
    t_tela = p("ela não aparece na tela", t_nao)
    selo(c, "Não aparece", *painel.ponto(240, 180), t_tela, t_porta - 0.05, ok=False, r=56)
    porta = painel.ponto(404, 172)
    anel(c, "A porta", *porta, 54, t_porta + 0.1, t1)
    seta(c, "Para a porta", (1065 - 205, 520), (porta[0] + 70, porta[1]), t_porta + 0.3, t1)
    rotulo(c, "Próxima aula", "Na próxima aula", 1065, 690, t_prox, t1, estilo="acao")
    salvar(c, "nao-aparece")


def aviso_jogo(painel, mensagens, t1):
    """A faixa do aviso no alto do jogo, com as mensagens trocando [(t, texto), ...], em letra que se lê no vídeo
    (30 px ou mais: na escala do jogo ela sairia com 22 px). Devolve a caixa da faixa (x0, y0, x1, y1)."""
    c = painel.c
    tam = max(30, round(13 * painel.s))
    x, y = painel.ponto(8, 8)
    w, h = 464 * painel.s, max(28 * painel.s, tam * 1.6)
    faixa = c.rect("Aviso · faixa", x, y, w, h, "#143d35", rx=6 * painel.s, op=0)
    c.nos.append(faixa)
    c.mostra(faixa, mensagens[0][0], t1)
    for k, (t, texto) in enumerate(mensagens):
        fim = mensagens[k + 1][0] if k + 1 < len(mensagens) else t1
        no = c.texto(f"Aviso · {k + 1}", texto, x + 14, y + h / 2 + tam * 0.36, tam, BRANCO, familia="Nunito", op=0)
        c.nos.append(no)
        c.mostra(no, t, fim)
    return x, y, x + w, y + h


def a2p4():
    """Farol A2P4: a lembrança da experiência (o aviso mudava quando o personagem pegava a chave), onde vai o bloco
    novo, a variável aviso e a mensagem no alto do jogo, o número que vira texto e a surpresa da próxima aula."""
    # 1. Lembra da experiência: quando o personagem pegava a chave, o aviso mudava.
    c, t0, t1 = cena("O aviso mudava", "Lembra da experiência da primeira parte", "do seu jogo mudar também!")
    t_pegava = p("Quando o personagem pegava a chave", t0)
    t_mudava = p("o aviso mudava", t_pegava)
    t_agora = p("Agora a gente vai fazer o aviso", t_mudava)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.7)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    t_pega = max(t_pegava + 1.2, t0 + 1.4)
    chave(painel, t0 + 0.1, t1, t_pega=t_pega)
    painel.personagem(t0 + 0.1, t1, ate_a_chave(t0 + 0.2, t_pega))
    x0, y0, x1, y1 = aviso_jogo(painel, [(t0 + 0.1, AVISO_1), (t_pega + 0.1, AVISO_2)], t1)
    moldura(c, "O aviso", x0 - 8, y0 - 8, x1 + 8, y1 + 8, t_mudava, t1)
    zappy_vivo(c, "celebrando", 1000, 600, 260, t_agora, t1)
    salvar(c, "o-aviso-mudava")

    # 2. O aviso muda no encontro: o bloco novo vai dentro dele, logo abaixo do bloco de temChave.
    c, t0, t1 = cena("Logo abaixo", "O aviso tem que mudar no encontro", "logo abaixo do bloco de tem chave.")
    t_bloco = p("o próximo bloco vai dentro do encontro", t0)
    t_abaixo = p("logo abaixo do bloco de tem chave", t_bloco)
    titulo(c, [("No ", False), ("encontro", True)], t0 + 0.05, t1)
    em = recorte(c, "area-temchave", 110, 280, 1.25, t0 + 0.05, t1)
    moldura_no(c, "O encontro", em, 26, 64, 740, 310, t0 + 0.4, t_bloco - 0.05)
    moldura_no(c, "temChave", em, 94, 204, 604, 272, t_bloco, t_abaixo - 0.05)
    moldura_no(c, "Logo abaixo", em, 94, 272, 740, 308, t_abaixo, t1)
    a, b = em(560, 308)
    anotacao(c, "Aqui", "Aqui", (a, b), t_abaixo + 0.2, t1, estilo="acao", centro=(a + 60, b + 170))
    salvar(c, "logo-abaixo")

    # 3. A variável aviso guarda a mensagem que aparece no alto do jogo.
    c, t0, t1 = cena("A variável aviso", "A variável aviso guarda a mensagem", "no alto do jogo.")
    t_alto = p("que aparece no alto do jogo", t0)
    titulo(c, [("A variável ", False), ("aviso", True)], t0 + 0.05, t1)
    # O jogo com o aviso no alto; a etiqueta "aviso" (o nome da variável) aponta para a mensagem.
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=330, s=1.7)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    x0, y0, x1, y1 = aviso_jogo(painel, [(t0 + 0.1, AVISO_1 + ".")], t1)
    anotacao(c, "Código · aviso", "aviso", ((x0 + x1) / 2 + 200, y1), t0 + 0.4, t1, estilo="codigo", tam="g",
             centro=(1110, 560))
    moldura(c, "No alto", x0 - 8, y0 - 8, x1 + 8, y1 + 8, t_alto, t1)
    salvar(c, "a-variavel-aviso")

    # 4. O aviso guarda uma mensagem, que é um texto: o número sai e entra o bloco de texto.
    c, t0, t1 = cena("Um texto", "Mas o aviso guarda uma mensagem", "por um bloco de texto.")
    t_texto = p("que é um texto", t0)
    t_troca = p("trocado por um bloco de texto", t_texto)
    titulo(c, [("Uma mensagem é ", False), ("texto", True)], t0 + 0.05, t1)
    em1 = recorte(c, "alterar-aviso-1", 140, 380, 2.2, t0 + 0.05, t1)
    a, b = em1(315, 28)
    selo(c, "Número", a, b - 100, t_texto, t1, ok=False)
    em2 = recorte(c, "alterar-aviso-texto", 140, 660, 2.2, t_troca, t1)
    moldura_no(c, "Texto", em2, 288, 4, 428, 52, t_troca + 0.4, t1)
    a, b = em2(358, 28)
    selo(c, "Texto", a + 190, b, t_troca + 0.5, t1, ok=True)
    salvar(c, "um-texto")

    # 5. A surpresa: está quase aqui; na próxima aula você descobre o que é.
    c, t0, t1 = cena("A surpresa", "E lembra da surpresa", "descobrir o que é.", atraso=0.5)
    t_quase = p("Ela está quase aqui", t0)
    t_prox = p("Na próxima aula você vai descobrir", t_quase)
    titulo(c, [("Lembra da ", False), ("surpresa", True), ("?", False)], t0 + 0.05, t_quase - 0.05)
    titulo(c, [("Está quase ", False), ("aqui", True)], t_quase, t_prox - 0.05)
    titulo(c, [("Na próxima ", False), ("aula", True)], t_prox, t1)
    zappy_vivo(c, "celebrando", 140, 460, 320, t0 + 0.1, t1)
    caixa_surpresa(c, 760, 900, t0 + 0.2, t1, chacoalha=[t_quase + 0.2, t_quase + 1.2], abre=t_prox + 0.4)
    salvar(c, "a-surpresa")


# ── Aula 3: a porta do farol (condição, se e senão), a cara do jogo e o lugar da chave ──────────────────────
PORTA = (404, 172)  # a porta do farol, no pé da torre (jogo de 480 x 360)
NA_PORTA = (370, 150)  # o personagem chegando à porta


def ate_a_porta(t0, t1, de=INICIO):
    """De `de` até a porta do farol: anda para a direita pelo caminho e encosta na porta."""
    return [(t0, *de)] + anda(t0, t1, de, NA_PORTA)[1:]


def figura_solta(c, nome, arq, cx, cy, lado, t0, t1, pop=True):
    """Uma arte do jogo solta na cena, centrada em (cx, cy), com `lado` px de largura."""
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


def nuvem_chuva(c, cx, cy, t0, t1, t_chuva, s=1.0):
    """Uma nuvem branca com gotas azuis caindo a partir de t_chuva."""
    filhos = [c.rect("degrau", -150 * s, -2 * s, 300 * s, 84 * s, "#B9C6D9", rx=42 * s)]
    for nome, x, y, r in (("bola esquerda", -78, 4, 52), ("bola do meio", 0, -34, 74), ("bola direita", 82, 6, 56)):
        filhos.append(c.rect(nome, (x - r) * s, (y - r) * s, 2 * r * s, 2 * r * s, BRANCO, rx=r * s))
    filhos.append(c.rect("base", -150 * s, -10 * s, 300 * s, 84 * s, BRANCO, rx=42 * s))
    g = c.grupo("Nuvem", cx, cy, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    for k, dx in enumerate((-100, -50, 0, 50, 100)):
        y0 = cy + 90 * s + (k % 2) * 20
        # A gota anda pela trilha "y" (o deslocamento do nó): o retângulo fica em y 0.
        gota = c.rect(f"Gota {k + 1}", cx + dx * s - 6, 0, 12, 34, "#2F7BFF", rx=6, op=0)
        gota["transform"]["y"] = y0
        c.nos.append(gota)
        a = t_chuva + 0.12 * k
        c.trilha(gota, "opacity", [(a - 0.01, 0, None), (a, 100, None), (t1 - 0.28, 100, None), (t1, 0, None)])
        ys, t = [], a
        while t + 0.55 < t1:
            ys += [(t, y0, None), (t + 0.5, y0 + 90, None), (t + 0.51, y0, None)]
            t += 0.55
        if ys:
            c.trilha(gota, "y", ys)
    return g


def guarda_chuva(c, nome, cx, cy, s, t0, t1, cor=None, pop=True):
    """Um guarda-chuva aberto (copa em gomos e cabo em J), centrado na copa em (cx, cy)."""
    cor = cor or ROXO_GC
    r = 120
    copa = [(r * math.cos(math.pi * (1 - k / 16)), -r * math.sin(math.pi * (1 - k / 16)) + 20) for k in range(17)]
    gomos = []
    for k in range(4):
        x0, x1 = -r + k * 60, -r + (k + 1) * 60
        gomos += [(x1 - 10, 32), ((x0 + x1) / 2, 44), (x0 + 10, 32)]
    pts = copa + list(reversed(gomos))
    filhos = [c.poly("copa", [(round(x * s, 1), round(y * s, 1)) for x, y in pts], cor),
              c.rect("cabo", -5 * s, 20 * s, 10 * s, 150 * s, TINTA, rx=5 * s),
              c.rect("gancho", -40 * s, 160 * s, 45 * s, 10 * s, TINTA, rx=5 * s),
              c.rect("ponta", -40 * s, 130 * s, 10 * s, 38 * s, TINTA, rx=5 * s),
              c.rect("bico", -4 * s, -r * s + 8 * s, 8 * s, 22 * s, TINTA, rx=4 * s)]
    g = c.grupo(nome, cx, cy, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=pop)
    return g


ROXO_GC = "#6D3BF5"


def cartao_com(c, nome, x, y, w, h, t0, t1):
    """O cartão branco (com degrau) onde vai um desenho."""
    g = c.grupo(f"Cartão · {nome}", x, y, [c.rect("degrau", 0, 8, w, h, "#B9C6D9", rx=36),
                                          c.rect("cartão", 0, 0, w, h, BRANCO, rx=36)], op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def seta_dupla(c, nome, centro, dx, dy, t0, t1, cor=AMARELO):
    """Duas setas saindo do centro para os dois lados (as duas direções, sem dizer qual é a que cresce)."""
    cx, cy = centro
    seta(c, f"{nome} · um lado", (cx, cy), (cx + dx, cy + dy), t0, t1, cor=cor)
    seta(c, f"{nome} · outro lado", (cx, cy), (cx - dx, cy - dy), t0, t1, cor=cor)


def a3p1():
    """Farol A3P1, parte de experiência, toda em animação: a porta usa temChave, a condição (a pergunta de sim ou
    não), a chuva e o guarda-chuva, a pergunta da porta, o e se for não, e a investigação com o Zappy."""
    # 1. O jogo já guarda temChave; o farol vai usar essa informação na porta.
    c, t0, t1 = cena("A porta usa temChave", "O seu jogo já guarda em", "chegar à porta dele.")
    t_farol = p("Agora o farol vai usar", 0)
    t_decidir = p("para decidir o que fazer", t_farol)
    titulo(c, [("O jogo ", False), ("guardou", True)], t0 + 0.05, t_farol - 0.05)
    titulo(c, [("O farol vai ", False), ("usar", True)], t_farol, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, ate_a_porta(t_farol, t_decidir + 1.2, (195, 141)))
    temchave(c, 1065, 450, [(t0 + 0.2, "verdadeiro")], t0 + 0.1, t1, w=390)
    porta = painel.ponto(*PORTA)
    seta(c, "Para a porta", (1065 - 200, 500), (porta[0] + 60, porta[1]), t_farol + 0.3, t1)
    anel(c, "A porta", *porta, 52, t_decidir, t1)
    salvar(c, "a-porta-usa-temchave")

    # 2. A condição: uma pergunta que o jogo faz para decidir; a resposta só pode ser sim ou não.
    c, t0, t1 = cena("A condição", "Uma pergunta que o jogo faz", "sim ou não.")
    t_cond = p("tem um nome: condição", t0)
    t_sn = p("só pode ser sim ou não", t_cond)
    titulo(c, [("Uma ", False), ("pergunta", True)], t0 + 0.05, t_cond - 0.05)
    titulo(c, [("Uma ", False), ("condição", True)], t_cond, t1)
    zappy_vivo(c, "pensando", 120, 460, 300, t0 + 0.1, t1)
    rotulo(c, "Pergunta", "?", 760, 520, t0 + 0.3, t1, estilo="escuro", tam="g")
    rotulo(c, "Condição", "Condição", 760, 680, t_cond + 0.1, t1, estilo="acao", tam="g")
    larg = largura_comum(c, ["Sim", "Não"], tam="g")
    selo(c, "Sim", 600 - larg / 2 - 64, 860, t_sn + 0.4, t1, ok=True)
    rotulo(c, "Sim", "Sim", 600, 860, t_sn + 0.3, t1, estilo="reacao", tam="g", largura=larg)
    selo(c, "Não", 1010 - larg / 2 - 64, 860, t_sn + 0.9, t1, ok=False)
    rotulo(c, "Não", "Não", 1010, 860, t_sn + 0.8, t1, estilo="termo", tam="g", largura=larg)
    salvar(c, "a-condicao")

    # 3. A chuva (a analogia do roteiro): "está chovendo?" decide se você leva o guarda-chuva.
    c, t0, t1 = cena("A chuva", "Sabe quando você pergunta", "leva o guarda-chuva.")
    t_chove = p("está chovendo", t0)
    t_resp = p("A resposta, sim ou não", t_chove)
    t_leva = p("se você leva o guarda-chuva", t_resp)
    titulo(c, [("Está ", False), ("chovendo", True), ("?", False)], t0 + 0.05, t_resp - 0.05)
    titulo(c, [("A resposta ", False), ("decide", True)], t_resp, t1)
    _, cabeca = zappy_vivo(c, "pensando", 120, 480, 300, t0 + 0.1, t1)
    balao_fala(c, "Chovendo", "Está chovendo?", cabeca, t_chove, t_resp - 0.05, tam=42, maxw=360)
    nuvem_chuva(c, 860, 400, t0 + 0.3, t1, t_chove + 0.2, s=0.8)
    w, h = 250, 230
    for k, (rot, ok, x) in enumerate((("Sim", True, 600), ("Não", False, 930))):
        t = t_resp + 0.3 + 0.5 * k
        cartao_com(c, rot, x, 570, w, h, t, t1)
        guarda_chuva(c, f"Guarda-chuva · {rot}", x + w / 2, 640, 0.62, t + 0.1, t1)
        selo(c, rot, x + w - 12, 582, t + 0.3, t1, ok=ok, r=38)
        rotulo(c, rot, rot, x + w / 2, 870, t + 0.2, t1, estilo="reacao" if ok else "termo",
               largura=largura_comum(c, ["Sim", "Não"]))
    moldura(c, "Leva", 590, 560, 860, 810, t_leva, t1)
    salvar(c, "a-chuva")

    # 4. A pergunta da porta: temChave é verdadeiro? É a condição da porta.
    c, t0, t1 = cena("A pergunta da porta", "No seu jogo, a porta do farol", "condição da porta.")
    t_nome = p("com o nome que o jogo usa", t0)
    t_cond = p("Essa é a condição da porta", t_nome)
    titulo(c, [("A porta ", False), ("pergunta", True)], t0 + 0.05, t_cond - 0.05)
    titulo(c, [("A condição da ", False), ("porta", True)], t_cond, t1)
    # A pergunta é longa: o jogo um pouco menor e a pergunta embaixo dele, ligada à porta.
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.35)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_PORTA)])
    porta = painel.ponto(*PORTA)
    anel(c, "A porta", *porta, 52, t0 + 0.4, t1)
    anotacao(c, "Código · Pergunta", "temChave é verdadeiro?", porta, t_nome + 0.2, t1, estilo="codigo",
             centro=(560, 900))
    rotulo(c, "Condição", "Condição", 1060, 560, t_cond + 0.1, t1, estilo="acao", tam="g")
    salvar(c, "a-pergunta-da-porta")

    # 5. E se a resposta for não? (a fala da Debinha no kids) Isso você vai testar.
    c, t0, t1 = cena("E se for não", "E se a resposta for não", "testar na experiência.", colar=True)
    t_acha = p("O que você acha", t0)
    t_testar = p("Isso você vai testar", t_acha)
    titulo(c, [("E se for ", False), ("não", True), ("?", False)], t0 + 0.05, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_PORTA)])
    temchave(c, 1065, 450, [(t0 + 0.3, "falso")], t0 + 0.2, t1, w=390)
    rotulo(c, "O que faz", "?", 1065, 640, t_acha, t1, estilo="escuro", tam="g")
    rotulo(c, "Testar", "Você vai testar", 1065, 800, t_testar, t1, estilo="acao")
    salvar(c, "e-se-for-nao")

    # 6. Agora você investiga: sem a chave e com a chave; o Zappy mostra o que testar.
    c, t0, t1 = cena("Investigue", "Agora você vai investigar", "repetir quando quiser.")
    t_sem = p("chega sem a chave", t0)
    t_com = p("e quando chega com a chave", t_sem)
    t_zappy = p("te mostrando o que testar", t_com)
    t_rep = p("você pode repetir", t_zappy)
    titulo(c, [("Hora de ", False), ("investigar", True)], t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 100, 430, 320, t0 + 0.1, t_zappy + 0.25)
    larg = largura_comum(c, ["Sem a chave", "Com a chave"])
    icone(c, "Sem a chave", 560, 520, 260, "#FFFFFF", "#B9C6D9", "aventureiro", 200, t_sem, t1)
    rotulo(c, "Sem a chave", "Sem a chave", 690, 860, t_sem + 0.1, t1, estilo="termo", largura=larg)
    icone(c, "Com a chave", 900, 520, 260, "#FFFFFF", "#B9C6D9", "chave-dourada", 170, t_com, t1)
    rotulo(c, "Com a chave", "Com a chave", 1030, 860, t_com + 0.1, t1, estilo="acao", largura=larg)
    _, cabeca = zappy_vivo(c, "falando", 100, 430, 320, t_zappy - 0.1, t1,
                           falas=[(t_zappy, t_rep - 0.1), (t_rep, t1 - 0.2)], pop=False)
    balao_fala(c, "Testar", "Eu te mostro o que testar!", cabeca, t_zappy, t_rep - 0.05, tam=42, maxw=420)
    balao_fala(c, "Repetir", "Pode repetir quando quiser!", cabeca, t_rep, t1, tam=42, maxw=420)
    salvar(c, "investigue")


def mapa_do_tesouro(c, x, y, w, h, t0, t1):
    """O mapa: papel claro com a grade de passos (cada quadradinho é um passo)."""
    filhos = [c.rect("degrau", 0, 10, w, h, "#C9A76A", rx=24), c.rect("papel", 0, 0, w, h, "#FFF4D6", rx=24)]
    passo = 70
    for k in range(1, int(w // passo)):
        filhos.append(c.rect("linha vertical", k * passo - 1.5, 24, 3, h - 48, "#E8D3A3"))
    for k in range(1, int(h // passo)):
        filhos.append(c.rect("linha horizontal", 24, k * passo - 1.5, w - 48, 3, "#E8D3A3"))
    g = c.grupo("Mapa", x, y, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, sobe=20)
    return g


def a3p6():
    """Farol A3P6, parte de experiência, toda em animação: a chave vai mudar de lugar, o mapa do tesouro (passos
    para os lados e para cima ou para baixo), o x e o y (sem dizer para onde o y cresce), a pergunta e a
    investigação com o Zappy."""
    # 1. A chave começa sempre no mesmo lugar; daqui a pouco você escolhe outro.
    c, t0, t1 = cena("O lugar da chave", "No seu jogo, a chave começa", "cada coisa na tela.")
    t_outro = p("você vai escolher outro lugar", 0)
    t_sabe = p("como o jogo sabe onde fica", t_outro)
    titulo(c, [("Sempre no mesmo ", False), ("lugar", True)], t0 + 0.05, t_outro - 0.05)
    titulo(c, [("Um lugar ", False), ("novo", True)], t_outro, t_sabe - 0.05)
    titulo(c, [("Onde fica cada ", False), ("coisa", True), ("?", False)], t_sabe, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    k = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16)
    anel(c, "A chave", *k, 46, max(t0 + 0.3, t_outro - 1.5), t1)
    for n_, (gx, gy) in enumerate(((160, 250), (280, 160))):
        rotulo(c, f"Outro lugar {n_ + 1}", "?", *painel.ponto(gx + 16, gy + 16), t_outro + 0.3 + 0.3 * n_,
               t_sabe - 0.05, estilo="escuro", tam="p")
    zappy_vivo(c, "pensando", 1010, 600, 260, t_sabe, t1)
    salvar(c, "o-lugar-da-chave")

    # 2. O mapa do tesouro: quantos passos para os lados e quantos para cima ou para baixo.
    c, t0, t1 = cena("O mapa do tesouro", "É como explicar o caminho", "para cima ou para baixo.")
    t_lados = p("quantos passos andar para os lados", t0)
    t_cima = p("andar para cima ou para baixo", t_lados)
    titulo(c, [("Um mapa do ", False), ("tesouro", True)], t0 + 0.05, t1)
    mx, my, passo = 200, 330, 70
    mapa_do_tesouro(c, mx, my, 840, 560, t0 + 0.1, t1)
    ini = (mx + passo * 1.5, my + passo * 6.5)
    meio = (mx + passo * 7.5, my + passo * 6.5)
    fim = (mx + passo * 7.5, my + passo * 2.5)
    figura_solta(c, "Tesouro", "chave-de-estrela", fim[0], fim[1], 110, t0 + 0.4, t1)
    figura_solta(c, "Quem procura", "aventureiro", ini[0], ini[1] - 20, 110, t0 + 0.4, t1)
    trilha(c, "Para os lados", (ini[0] + 50, ini[1]), ((ini[0] + meio[0]) / 2, ini[1] - 4), (meio[0], meio[1]),
           t_lados, t1, n=8)
    trilha(c, "Para cima", (meio[0], meio[1] - 30), (meio[0] + 4, (meio[1] + fim[1]) / 2), (fim[0], fim[1] + 60),
           t_cima, t1, n=6)
    rotulo(c, "Lados", "Para os lados", (ini[0] + meio[0]) / 2, ini[1] + 70, t_lados + 0.3, t1, estilo="acao")
    rotulo(c, "Cima ou baixo", "Para cima ou baixo", meio[0] + 230, (meio[1] + fim[1]) / 2, t_cima + 0.3, t1,
           estilo="termo")
    salvar(c, "o-mapa-do-tesouro")

    # 3. O x e o y: o x cuida dos lados (horizontal), o y de cima e de baixo (vertical).
    c, t0, t1 = cena("O x e o y", "No jogo, o lugar da chave", "a direção vertical.")
    t_xy = p("o x e o y", t0)
    t_x = p("O x cuida dos lados", t_xy)
    t_y = p("O y cuida de cima e de baixo", t_x)
    titulo(c, [("Dois ", False), ("números", True)], t0 + 0.05, t_x - 0.05)
    titulo(c, [("O ", False), ("x", True), (" e o ", False), ("y", True)], t_x, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    k = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 16)
    anel(c, "A chave", *k, 46, t0 + 0.3, t1)
    larg = largura_comum(c, ["x · horizontal", "y · vertical"], estilo="codigo")
    rotulo(c, "Código · x", "x", 1065, 480, t_xy, t_x - 0.05, estilo="codigo", tam="g")
    rotulo(c, "Código · y", "y", 1065, 620, t_xy + 0.3, t_x - 0.05, estilo="codigo", tam="g")
    seta_dupla(c, "Horizontal", (k[0], k[1] + 70), 150, 0, t_x + 0.1, t1)
    rotulo(c, "Código · horizontal", "x · horizontal", 1065, 480, t_x + 0.2, t1, estilo="codigo", largura=larg)
    seta_dupla(c, "Vertical", (k[0] - 80, k[1] + 150), 0, 110, t_y + 0.1, t1, cor="#FFFFFF")
    rotulo(c, "Código · vertical", "y · vertical", 1065, 620, t_y + 0.2, t1, estilo="codigo", largura=larg)
    # "a direção que também se chama horizontal" e "a direção vertical": o nome de cada direção na palavra.
    t_h = p("também se chama horizontal", t_x)
    t_v = p("a direção vertical", t_y)
    larg2 = largura_comum(c, ["Horizontal", "Vertical"])
    rotulo(c, "Horizontal", "Horizontal", 1065, 800, t_h + 0.3, t_y - 0.05, estilo="acao", largura=larg2)
    rotulo(c, "Vertical", "Vertical", 1065, 800, t_v, t1, estilo="termo", largura=larg2)
    salvar(c, "o-x-e-o-y")

    # 4. A pergunta (a fala da Debinha no kids): quando o y aumenta, a chave sobe ou desce? Você vai testar.
    c, t0, t1 = cena("Sobe ou desce", "Mas, quando o y aumenta", "testar na experiência.", colar=True)
    t_acha = p("O que você acha", t0)
    t_testar = p("Isso você vai testar", t_acha)
    titulo(c, [("Sobe ou ", False), ("desce", True), ("?", False)], t0 + 0.05, t1)
    # A pergunta é da Debinha, que entra grande à esquerda (até x 900): enquanto ela fala, só a coluna da direita
    # (y aumenta, Sobe?, Desce?); o jogo, com a seta na chave, entra quando ela sai, no "O que você acha?".
    t_jogo = t_acha - 0.3
    painel = Painel(c, t_jogo, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t_jogo + 0.05, t1)
    painel.personagem(t_jogo + 0.05, t1, [(t_jogo, *INICIO)])
    k = painel.ponto(CHAVE[0] + 16, CHAVE[1] + 120)
    seta_dupla(c, "Sobe ou desce", k, 0, 120, t_jogo + 0.3, t1)
    rotulo(c, "Código · y aumenta", "y aumenta", 1100, 430, t0 + 0.4, t1, estilo="codigo")
    t_sobe = p("a chave sobe", t0)
    t_desce = p("ou desce", t_sobe)
    larg_sd = largura_comum(c, ["Sobe?", "Desce?"])
    rotulo(c, "Sobe", "Sobe?", 1100, 560, t_sobe + 0.3, t1, estilo="termo", largura=larg_sd)
    rotulo(c, "Desce", "Desce?", 1100, 670, t_desce + 0.2, t1, estilo="termo", largura=larg_sd)
    rotulo(c, "Testar", "Você vai testar", 1100, 800, t_testar, t1, estilo="acao")
    salvar(c, "sobe-ou-desce")

    # 5. Agora você investiga: x e y aumentando e diminuindo; o Zappy mostra o que testar.
    c, t0, t1 = cena("Investigue", "Agora você vai investigar", "repetir quando quiser.")
    t_aum = p("aumentam", t0)
    t_dim = p("e quando diminuem", t_aum)
    # "para onde a chave vai": a chave com as setas para todos os lados, antes dos dois cartões.
    t_onde = p("para onde a chave vai", t0)
    figura_solta(c, "Para onde", "chave-dourada", 820, 640, 150, t_onde, t_aum - 0.05)
    seta_dupla(c, "Para os lados", (820, 640), 200, 0, t_onde + 0.3, t_aum - 0.05)
    seta_dupla(c, "Para cima e para baixo", (820, 640), 0, 160, t_onde + 0.5, t_aum - 0.05, cor="#FFFFFF")
    t_zappy = p("te mostrando o que testar", t_dim)
    t_rep = p("você pode repetir", t_zappy)
    titulo(c, [("Hora de ", False), ("investigar", True)], t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 100, 430, 320, t0 + 0.1, t_zappy + 0.25)
    larg = largura_comum(c, ["Aumenta", "Diminui"])
    icone(c, "Aumenta", 560, 520, 260, "#FFFFFF", "#B9C6D9", "chave-dourada", 150, t_aum, t1)
    rotulo(c, "Mais", "+", 800, 530, t_aum + 0.3, t1, estilo="reacao", tam="p")
    rotulo(c, "Aumenta", "Aumenta", 690, 860, t_aum + 0.1, t1, estilo="acao", largura=larg)
    icone(c, "Diminui", 900, 520, 260, "#FFFFFF", "#B9C6D9", "chave-dourada", 150, t_dim, t1)
    rotulo(c, "Menos", "−", 1140, 530, t_dim + 0.3, t1, estilo="escuro", tam="p")
    rotulo(c, "Diminui", "Diminui", 1030, 860, t_dim + 0.1, t1, estilo="termo", largura=larg)
    _, cabeca = zappy_vivo(c, "falando", 100, 430, 320, t_zappy - 0.1, t1,
                           falas=[(t_zappy, t_rep - 0.1), (t_rep, t1 - 0.2)], pop=False)
    balao_fala(c, "Testar", "Eu te mostro o que testar!", cabeca, t_zappy, t_rep - 0.05, tam=42, maxw=420)
    balao_fala(c, "Repetir", "Pode repetir quando quiser!", cabeca, t_rep, t1, tam=42, maxw=420)
    salvar(c, "investigue")


def painel_versao(c, t0, t1, x0, y0, s, fundo="praia-tropical", personagem="aventureiro",
                  farol="farol-listrado-apagado", barco="veleiro", chave_arte="chave-dourada"):
    """Uma versão do jogo (as artes que a criança escolhe) num cartão, nas posições do jogo de 480 x 360."""
    p_ = Painel.__new__(Painel)
    p_.c, p_.x0, p_.y0, p_.s, p_.amplia = c, x0, y0, s, 1.3
    _, w, _ = c.imagem(fundo)
    p_.fundo, _ = c.bloco(fundo, x0, y0, 480 * s / w, fundo=BRANCO, pad=12)
    c.mostra(p_.fundo, t0, t1)
    figs = {}
    for nome, arq, x, y, lado in (("Farol", farol, 328, 40, 152), ("Barco", barco, 392, 240, 88),
                                  ("Chave", chave_arte, *CHAVE, 32), ("Personagem", personagem, *INICIO, 64)):
        figs[nome] = p_.figura(nome, arq, x, y, lado, t0 + 0.05, t1)
    return p_, figs


def faixa_aviso(c, nome, x, y, w, mensagens, t1, h=70, tam=30):
    """Uma faixa de aviso do jogo (fundo escuro), com as mensagens trocando: [(t, texto), ...]."""
    filhos = [c.rect("fundo", 0, 0, w, h, "#143d35", rx=14)]
    g = c.grupo(f"Aviso · {nome}", x, y, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, mensagens[0][0], t1, sobe=12)
    for k, (t, texto) in enumerate(mensagens):
        fim = mensagens[k + 1][0] if k + 1 < len(mensagens) else t1
        no = c.texto(f"Aviso · {nome} · {k + 1}", texto, x + 56, y + h / 2 + tam * 0.36, tam, BRANCO,
                     familia="Nunito", op=0)
        c.nos.append(no)
        c.mostra(no, t, fim)
    return g


def a3p4():
    """Farol A3P4: a surpresa (as versões do jogo), a galeria das opções do Passo a passo e as duas imagens do
    farol, do mesmo modelo."""
    # 1. A surpresa chegou: muitas versões do jogo (outro personagem, outro cenário, outro barco).
    c, t0, t1 = cena("Muitas versões", "Sua missão deu certo", "você vai criar?")
    t_vers = p("olha quantas versões", 0)
    t_pers = p("outro personagem", t_vers)
    t_cen = p("outro cenário", t_pers)
    t_barco = p("outro barco", t_cen)
    t_comb = p("Que combinação você vai criar", t_barco)
    titulo(c, [("A ", False), ("surpresa", True), ("!", False)], t0 + 0.05, t_vers - 0.05)
    titulo(c, [("Muitas ", False), ("versões", True)], t_vers, t_comb - 0.05)
    titulo(c, [("A sua ", False), ("combinação", True)], t_comb, t1)
    caixa_surpresa(c, 690, 880, t0 + 0.05, t_vers - 0.05, abre=t0 + 0.5)
    s_, bx, by = 1.1, 680, 400
    _, a = painel_versao(c, t_vers, t1, 120, by, s_)
    _, b = painel_versao(c, t_vers + 0.4, t1, bx, by, s_, fundo="noite-na-ilha", personagem="pirata",
                         farol="farol-de-pedra-apagado", barco="barco-pirata", chave_arte="chave-de-estrela")
    for t, nome, (x, y, r) in ((t_pers, "Personagem", (INICIO[0] + 32, INICIO[1] + 32, 66)),
                               (t_barco, "Barco", (436, 284, 72))):
        anel(c, f"Outro {nome}", bx + x * s_, by + y * s_, r, t + 0.1, t + 1.6, pulsos=1)
    moldura(c, "Outro cenário", bx - 12, by - 12, bx + 480 * s_ + 12, by + 360 * s_ + 12, t_cen + 0.1, t_cen + 1.4)
    rotulo(c, "Combinação", "?", 1180, 330, t_comb + 0.1, t1, estilo="escuro", tam="g")
    salvar(c, "muitas-versoes")

    # 2. A galeria do Passo a passo: todas as opções, cada uma com o desenho e o nome.
    c, t0, t1 = cena("As opções", "Olha aqui: estas são todas as opções", "fica no seu jogo.")
    t_est = p("No Estúdio, a lista de imagens", t0)
    t_nome = p("com o mesmo nome", t_est)
    t_fica = p("o que você escolher fica no seu jogo", t_nome)
    titulo(c, [("Todas as ", False), ("opções", True)], t0 + 0.05, t1)
    # (rótulo, artes, lado do PNG na cena, passo): as artes têm borda transparente larga, então o PNG sai grande.
    linhas = [("Personagem", ["aventureiro", "pirata", "robo", "marinheira", "menina-de-laco", "menino-de-bone",
                              "exploradora-de-chapeu", "mergulhador"], 150, 102),
              ("Barco", ["veleiro", "barco-pirata", "barco-de-pesca", "lancha"], 150, 140),
              ("Chave", ["chave-dourada", "chave-prateada", "chave-de-estrela"], 130, 130),
              ("Farol", ["farol-listrado-apagado", "farol-colorido-apagado", "farol-de-madeira-apagado",
                         "farol-de-pedra-apagado"], 160, 130),
              ("Cenário", ["praia-tropical", "noite-na-ilha", "ilha-nevada", "costa-rochosa"], 136, 160)]
    larg = largura_comum(c, [n for n, _, _, _ in linhas], tam="p")
    for k, (rot, artes, lado, passo) in enumerate(linhas):
        y = 365 + 136 * k
        t = t0 + 0.3 + 0.55 * k
        rotulo(c, rot, rot, 230, y, t, t1, estilo="termo", tam="p", largura=larg)
        for j, arq in enumerate(artes):
            figura_solta(c, f"{rot} {j + 1}", arq, 450 + passo * j, y, lado, t + 0.08 * j, t1)
    # "Um desenho pequeno de cada uma, com o mesmo nome": o nome do pirata embaixo dele.
    moldura(c, "Pirata", 502, 313, 602, 421, t_est + 0.3, t1)
    rotulo(c, "Código · pirata", "pirata", 552, 283, t_nome, t1, estilo="codigo", tam="p")
    selo(c, "Fica no jogo", 1200, 330, t_fica + 0.2, t1, ok=True)
    salvar(c, "as-opcoes")

    # 3. O farol tem duas imagens (apagado no começo, aceso na resposta do sim), sempre do mesmo modelo.
    c, t0, t1 = cena("Duas imagens do farol", "O farol tem duas imagens", "troque as duas.")
    t_aceso = p("e o farol aceso", t0)
    t_mesmo = p("precisam ser do mesmo modelo", t_aceso)
    t_troca = p("se você trocar o farol", t_mesmo)
    titulo(c, [("Duas imagens do ", False), ("farol", True)], t0 + 0.05, t_mesmo - 0.05)
    titulo(c, [("O mesmo ", False), ("modelo", True)], t_mesmo, t1)
    larg = largura_comum(c, ["Começo", "Sim"])
    pares = [(t0 + 0.2, t_aceso, "farol-listrado-apagado", "farol-listrado-aceso", True, t_mesmo - 0.05),
             (t_mesmo + 0.1, t_mesmo + 0.5, "farol-de-pedra-apagado", "farol-listrado-aceso", False, t_troca - 0.05),
             (t_troca + 0.1, t_troca + 0.5, "farol-de-pedra-apagado", "farol-de-pedra-aceso", True, t1)]
    for k, (ta, tb, apagado, aceso, ok, fim) in enumerate(pares):
        figura_solta(c, f"Apagado {k + 1}", apagado, 420, 600, 320, ta, fim)
        figura_solta(c, f"Aceso {k + 1}", aceso, 870, 600, 320, tb, fim)
        if k:
            selo(c, f"Modelo {k + 1}", 1100, 420, tb + 0.3, fim, ok=ok, r=50)
    seta(c, "Acende", (590, 600), (700, 600), t_aceso + 0.2, t1)
    rotulo(c, "Começo", "Começo", 420, 930, t0 + 0.3, t1, estilo="termo", largura=larg)
    rotulo(c, "Sim", "Sim", 870, 930, t_aceso + 0.1, t1, estilo="reacao", largura=larg)
    salvar(c, "duas-imagens-do-farol")


CARTAO_ESCURO = "#1F4E8C"


def a3p5():
    """Farol A3P5: os quatro avisos do jogo (o do começo, o da chave, o de quando falta a chave e o da
    comemoração), e cada um vira o seu."""
    c, t0, t1 = cena("Os quatro avisos", "Agora escreva os avisos", "fica no seu jogo.")
    momentos = [p("o do começo", t0), p("o de quando a chave é pega", t0), p("o de quando falta a chave", t0),
                p("o de quando o farol acende", t0)]
    t_texto = p("você muda só o texto", momentos[-1])
    t_jeito = p("do jeito que quiser", t_texto)
    t_fica = p("fica no seu jogo", t_jeito)
    titulo(c, [("Quatro ", False), ("avisos", True)], t0 + 0.05, t_texto - 0.05)
    titulo(c, [("Do seu ", False), ("jeito", True)], t_texto, t1)
    velhos = [AVISO_1 + ".", AVISO_2, "A porta não abriu. Falta a chave.", "Você acendeu o farol! Olhe o barco chegando."]
    artes = ["aventureiro", "chave-dourada", "farol-listrado-apagado", "farol-listrado-aceso"]
    # Um aviso por vez (criança não lê quatro frases juntas): o número dele, o desenho do momento e a faixa.
    for k, t in enumerate(momentos):
        fim = momentos[k + 1] - 0.05 if k + 1 < len(momentos) else t_texto - 0.05
        num = c.grupo(f"Número {k + 1}", 470 + 120 * k, 380, [
            c.rect("degrau", -34, -29, 68, 68, AMARELO_DEGRAU, rx=34), c.rect("disco", -34, -34, 68, 68, AMARELO, rx=34),
            c.texto("número", str(k + 1), 0, 15, 42, TINTA, ancora="middle")], op=0)
        c.nos.append(num)
        c.mostra(num, t, t1, pop=True)
        # Cartão azul-escuro: o farol aceso (branco e amarelo) sumia no cartão branco.
        icone(c, f"Momento {k + 1}", 500, 430, 300, CARTAO_ESCURO, "#122E57", artes[k], 240, t, fim)
    faixa_aviso(c, "do jogo", 210, 760, 900, [(t, velhos[k]) for k, t in enumerate(momentos)]
                + [(t_jeito, "Ache a chave da ilha!")], t1)
    icone(c, "Do seu jeito", 500, 430, 300, CARTAO_ESCURO, "#122E57", "aventureiro", 240, t_texto, t1)
    moldura(c, "Só o texto", 250, 748, 1122, 842, t_texto + 0.1, t_jeito)
    selo(c, "Fica no jogo", 1150, 380, t_fica + 0.2, t1, ok=True)
    salvar(c, "os-quatro-avisos")


def mural(c, x, y, w, h, t0, t1, cartoes):
    """O Mural: um quadro com os jogos publicados, cada um num cartão com a imagem do jogo. cartoes =
    [(t, arte), ...]."""
    filhos = [c.rect("degrau", 0, 10, w, h, "#B9C6D9", rx=36), c.rect("quadro", 0, 0, w, h, BRANCO, rx=36),
              c.texto("título", "Mural dos Criadores", 48, 74, 44, TINTA)]
    g = c.grupo("Mural", x, y, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, sobe=20)
    cw, ch = (w - 48 * 2 - 30 * 2) / 3, (w - 48 * 2 - 30 * 2) / 3 * 0.75
    for k, (t, arte) in enumerate(cartoes):
        cx = x + 48 + (cw + 30) * (k % 3)
        cy = y + 110 + (ch + 30) * (k // 3)
        _, w_, _ = c.imagem(arte)
        cartao_img, _ = c.bloco(arte, cx, cy, cw / w_, fundo="#DCE6F2", pad=8)
        c.mostra(cartao_img, t, t1, pop=True)
    return g


def a3p8():
    """Farol A3P8: o Mural (onde ficam os jogos publicados, para a família e os amigos jogarem), o seu jogo no
    Mural e o link que abre até no celular."""
    # 1. O jogo está pronto; o Mural é onde ficam os jogos publicados; publicar é se quiser.
    c, t0, t1 = cena("O Mural", "Seu jogo está pronto", "a jornada sem publicar.")
    t_mural = p("O Mural é o lugar da plataforma", t0)
    t_fam = p("a sua família e os seus amigos", t_mural)
    t_concl = p("Você também pode clicar em Concluir aula", t_fam)
    titulo(c, [("Seu jogo está ", False), ("pronto", True)], t0 + 0.05, t_mural - 0.05)
    titulo(c, [("O ", False), ("Mural", True)], t_mural, t_concl - 0.05)
    titulo(c, [("Se você ", False), ("quiser", True)], t_concl, t1)
    painel_versao(c, t0 + 0.05, t_mural - 0.05, 300, 340, 1.2)
    mural(c, 140, 320, 800, 560, t_mural, t1, [(t_mural + 0.4, "capa-farol"), (t_mural + 0.6, "noite-na-ilha"),
                                               (t_mural + 0.8, "ilha-nevada"), (t_mural + 1.0, "costa-rochosa")])
    for k, arq in enumerate(("menina-de-laco", "menino-de-bone", "marinheira")):
        figura_solta(c, f"Quem joga {k + 1}", arq, 1080 + 70 * (k % 2), 430 + 190 * k, 240, t_fam + 0.25 * k,
                     t_concl - 0.05)
    larg = largura_comum(c, ["Publicar", "Concluir aula"])
    rotulo(c, "Publicar", "Publicar", 1100, 560, t_concl + 0.2, t1, estilo="acao", largura=larg)
    rotulo(c, "Concluir", "Concluir aula", 1100, 700, t_concl + 0.6, t1, estilo="termo", largura=larg)
    salvar(c, "o-mural")

    # 2. O seu jogo no Mural: a família e os amigos jogam o jogo que você criou.
    c, t0, t1 = cena("No Mural", "Seu jogo está no Mural", "o jogo que você criou.")
    t_fam = p("a sua família e os seus amigos", t0)
    titulo(c, [("Seu jogo no ", False), ("Mural", True)], t0 + 0.05, t1)
    mural(c, 140, 320, 800, 560, t0 + 0.05, t1, [(t0 + 0.1, "noite-na-ilha"), (t0 + 0.1, "ilha-nevada"),
                                                (t0 + 0.6, "capa-farol")])
    # O terceiro cartão (o jogo novo): cartões de (800 - 96 - 60) / 3 = 215 px, a partir de x 188 e y 430.
    raios(c, "Seu jogo", 188 + 2 * 245 + 107, 430 + 80, 140, t0 + 0.8, t1)
    for k, arq in enumerate(("menina-de-laco", "menino-de-bone", "marinheira")):
        figura_solta(c, f"Quem joga {k + 1}", arq, 1080 + 70 * (k % 2), 430 + 190 * k, 240, t_fam + 0.25 * k, t1)
    salvar(c, "no-mural")

    # 3. Quem recebe o link joga direto, até no celular.
    c, t0, t1 = cena("No celular", "Quem receber o link", "até no celular.")
    t_cel = p("até no celular", t0)
    titulo(c, [("Até no ", False), ("celular", True)], t0 + 0.05, t1)
    rotulo(c, "Link", "Link de jogar", 420, 600, t0 + 0.1, t1, estilo="acao")
    seta(c, "Abre", (600, 600), (700, 600), t0 + 0.4, t1)
    cel = c.grupo("Celular", 740, 300, [c.rect("degrau", 0, 10, 340, 680, "#0B1B3A", rx=52),
                                         c.rect("corpo", 0, 0, 340, 680, "#14213D", rx=52),
                                         c.rect("alto-falante", 140, 26, 60, 10, "#3A4A6A", rx=5)], op=0)
    c.nos.append(cel)
    c.mostra(cel, t0 + 0.3, t1, pop=True)
    _, w_, _ = c.imagem("praia-tropical")
    tela, _ = c.bloco("praia-tropical", 760, 520, 300 / w_, fundo=BRANCO, pad=0)
    # O jogo acende na tela logo depois do celular; "até no celular" é a fala do fim da cena, e o jogo entrando nela
    # ficava meio segundo antes da transição (Farol A3P8, 28/11/2026).
    c.mostra(tela, t0 + 0.8, t1)
    selo(c, "Joga", 1090, 330, min(t_cel, t1 - 0.8), t1, ok=True)
    salvar(c, "no-celular")


AVISO_FALTA = "A porta não abriu. Falta a chave."
AVISO_ACENDEU = "Você acendeu o farol! Olhe o barco chegando."


def a3p2():
    """Farol A3P2: a lembrança da experiência (sem a chave, a porta avisava que falta a chave), o encontro com o
    farol na área Quando acontecer, o bloco Se, o valor da variável e os espaços das duas respostas."""
    # 1. Lembra da experiência: a porta perguntava se tinha a chave; com o não, avisava que falta a chave.
    c, t0, t1 = cena("Falta a chave", "Lembra da experiência da parte anterior", "começando por esse aviso!")
    t_perg = p("A porta perguntava", t0)
    t_nao = p("Com a resposta não", t_perg)
    t_agora = p("Agora a gente vai ensinar", t_nao)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1)
    painel.personagem(t0 + 0.1, t1, ate_a_porta(t0 + 0.2, t_perg - 0.1))
    x0, y0, x1, y1 = aviso_jogo(painel, [(t0 + 0.1, AVISO_1), (t_nao + 0.6, AVISO_FALTA)], t1)
    anel(c, "A porta", *painel.ponto(*PORTA), 52, t_perg, t_nao)
    temchave(c, 1065, 470, [(t_perg + 0.2, "falso")], t_perg, t_agora - 0.05, w=390)
    selo(c, "Não", 1065, 660, t_nao + 0.2, t_agora - 0.05, ok=False, r=50)
    # "Começando por esse aviso": a moldura no aviso, na palavra.
    moldura(c, "Aviso", x0 - 8, y0 - 8, x1 + 8, y1 + 8, p("começando por esse aviso", t_agora), t1)
    # "Agora a gente vai ensinar o farol do seu jogo": o Zappy comemora no lugar da caixa.
    zappy_vivo(c, "celebrando", 990, 480, 300, t_agora, t1)
    salvar(c, "falta-a-chave")

    # 2. Chegar ao farol é um encontro, como pegar a chave; os encontros ficam na área Quando acontecer.
    c, t0, t1 = cena("O encontro com o farol", "Primeiro, o jogo precisa perceber", "na área Quando acontecer.")
    t_enc = p("Chegar ao farol é um encontro", t0)
    t_como = p("como pegar a chave", t_enc)
    t_area = p("os encontros ficam na área", t_como)
    titulo(c, [("Chegar ao ", False), ("farol", True)], t0 + 0.05, t_enc - 0.05)
    titulo(c, [("Um ", False), ("encontro", True)], t_enc, t_area - 0.05)
    titulo(c, [("Na área ", False), ("Quando acontecer", True)], t_area, t1)
    fim_jogo = t_area - 0.05
    painel = Painel(c, t0 + 0.05, fim_jogo, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, fim_jogo, sem=("chave",))
    painel.personagem(t0 + 0.1, fim_jogo, ate_a_porta(t0 + 0.2, t_enc - 0.2))
    raios(c, "No farol", *painel.ponto(PORTA[0] - 10, PORTA[1] - 10), 70, t_enc, fim_jogo)
    rotulo(c, "Encontro", "Encontro", 1080, 470, t_enc + 0.2, fim_jogo, estilo="acao")
    icone(c, "Como a chave", 960, 560, 230, "#FFFFFF", "#B9C6D9", "chave-dourada", 160, t_como, fim_jogo)
    em = recorte(c, "area-encontro-chave", 160, 330, 1.2, t_area, t1)
    moldura_no(c, "Quando acontecer", em, 0, 0, 400, 56, t_area + 0.3, t1)
    salvar(c, "o-encontro-com-o-farol")

    # 3. Para fazer uma pergunta, o jogo usa o bloco Se: ele faz a pergunta da porta.
    c, t0, t1 = cena("O bloco Se", "Para fazer uma pergunta", "a pergunta da porta.")
    t_se = p("usa o bloco c", t0)  # a transcrição escreve "Se" como "c"
    t_porta = p("vai fazer a pergunta da porta", t_se)
    titulo(c, [("Para ", False), ("perguntar", True)], t0 + 0.05, t_se - 0.05)
    titulo(c, [("O bloco ", False), ("Se", True)], t_se, t1)
    em = recorte(c, "se-pronto", 130, 420, 1.5, t_se, t1)
    rotulo(c, "Pergunta", "?", 900, 360, t0 + 0.3, t_se - 0.05, estilo="escuro", tam="g")
    a, b = em(40, 40)
    anotacao(c, "Se", "Pergunta", (a, b - 20), t_se + 0.4, t1, estilo="acao", centro=(a + 40, b - 150))
    icone(c, "A porta", 960, 450, 260, "#FFFFFF", "#B9C6D9", "farol-listrado-apagado", 220, t_porta, t1)
    seta(c, "Da porta", (950, 580), (a + 500, 560), t_porta + 0.3, t1)
    salvar(c, "o-bloco-se")

    # 4. A pergunta certa é sobre temChave: o bloco valor da variável traz o que temChave guarda.
    c, t0, t1 = cena("Valor da variável", "A pergunta certa é sobre", "o que tem chave guarda")
    t_bloco = p("O bloco que traz", t0)
    titulo(c, [("A pergunta ", False), ("certa", True)], t0 + 0.05, t_bloco - 0.05)
    titulo(c, [("O que ", False), ("temChave", True), (" guarda", False)], t_bloco, t1)
    temchave(c, 440, 500, [(t0 + 0.3, "verdadeiro")], t0 + 0.1, t1, w=540)
    em = recorte(c, "valor-temchave", 620, 700, 2.0, t_bloco, t1)
    seta(c, "Traz", (560, 610), (640, 690), t_bloco + 0.2, t1)
    selo(c, "Traz", 1222, 700, t_bloco + 0.5, t1, ok=True)
    salvar(c, "valor-da-variavel")

    # 5. E onde vai o aviso (a fala da Debinha)? No próprio Se: cada resposta tem o seu espaço, com um nome.
    c, t0, t1 = cena("Os espaços do Se", "E onde eu escrevo", "com um nome.")
    t_proprio = p("Num espaço do próprio c", t0)
    t_duas = p("o sim e o não", t_proprio)
    t_nome = p("cada resposta tem o seu espaço", t_duas)
    titulo(c, [("E o ", False), ("aviso", True), ("?", False)], t0 + 0.05, t_proprio - 0.05)
    titulo(c, [("Um espaço para cada ", False), ("resposta", True)], t_proprio, t1)
    em = recorte(c, "se-senao", 200, 360, 1.7, t_proprio, t1)
    larg = largura_comum(c, ["Sim", "Não"], tam="g")
    for k, (rot, ok, y_slot) in enumerate((("Sim", True, 94), ("Não", False, 172))):
        a, b = em(372, y_slot)
        t = t_duas + 0.5 * k
        selo(c, rot, a + 90, b, t + 0.2, t1, ok=ok)
        rotulo(c, rot, rot, a + 230, b, t, t1, estilo="reacao" if ok else "termo", tam="g", largura=larg)
    for k, y_slot in enumerate((58, 136)):
        moldura_no(c, f"Espaço {k + 1}", em, 4, y_slot, 376, y_slot + 70, t_nome + 0.3 * k, t1)
    salvar(c, "os-espacos-do-se")


def farol_acende(painel, t0, t1, t_acende):
    """O farol do jogo apagado e, a partir de t_acende, aceso (troca de imagem, com os raios de luz)."""
    c = painel.c
    apagado = painel.figura("Farol apagado", "farol-listrado-apagado", 328, 40, 152, None, None)
    aceso = painel.figura("Farol aceso", "farol-listrado-aceso", 328, 40, 152, None, None)
    c.trilha(apagado, "opacity", [(t0 - 0.01, 0, None), (t0, 0, None), (t0 + 0.28, 100, None),
                                  (t_acende - 0.01, 100, None), (t_acende, 0, None)])
    c.trilha(aceso, "opacity", [(t_acende - 0.01, 0, None), (t_acende, 100, None), (t1 - 0.28, 100, None),
                                (t1, 0, None)])
    raios(c, "Acendeu", *painel.ponto(404, 70), 70, t_acende, min(t1, t_acende + 2.0))


def barco_chega(painel, t0, t1, t_chega, ate=(318, 246)):
    """O barco no mar e, a partir de t_chega, vindo para perto do farol."""
    c = painel.c
    g = painel.figura("Barco", "veleiro", 392, 240, 88, t0, t1)
    gx, gy = g["transform"]["x"], g["transform"]["y"]
    dx, dy = (ate[0] - 392) * painel.s, (ate[1] - 240) * painel.s
    c.trilha(g, "x", [(t_chega, gx, SUAVE), (t_chega + 2.2, gx + dx, None)])
    c.trilha(g, "y", [(t_chega, gy, SUAVE), (t_chega + 2.2, gy + dy, None)])
    return g


def a3p3():
    """Farol A3P3: a lembrança da experiência (com a chave, a porta acendia o farol), os três blocos do sim, a
    variável ganhou que chama o barco, a troca de imagem que acende o farol e o aviso para quem joga."""
    # 1. Lembra da experiência: com a chave, a resposta era sim e a porta acendia o farol.
    c, t0, t1 = cena("Com a chave", "Lembra da experiência da primeira parte", "no então do seu jogo!")
    t_sim = p("a resposta era sim", t0)
    t_acendia = p("a porta acendia o farol", t_sim)
    t_agora = p("Agora a gente vai pôr", t_acendia)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("Agora no ", False), ("seu jogo", True)], t_agora, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave", "farol", "barco"))
    farol_acende(painel, t0 + 0.1, t1, t_acendia + 0.3)
    barco_chega(painel, t0 + 0.1, t1, t_acendia + 0.8)
    painel.personagem(t0 + 0.1, t1, ate_a_porta(t0 + 0.2, t_sim - 0.1, (195, 141)))
    temchave(c, 1065, 450, [(t0 + 0.3, "verdadeiro")], t0 + 0.2, t_agora - 0.05, w=390)
    selo(c, "Sim", 1065, 640, t_sim + 0.2, t_agora - 0.05, ok=True, r=50)
    zappy_vivo(c, "celebrando", 990, 480, 300, t_agora, t1)
    salvar(c, "com-a-chave")

    # 2. A resposta do sim tem três blocos: um chama o barco, um acende a luz e um avisa quem joga.
    c, t0, t1 = cena("Três blocos", "A resposta do sim vai ter três blocos", "para quem está jogando.")
    momentos = [p("um que chama o barco", t0), p("um que acende a luz", t0), p("e um aviso para quem", t0)]
    # "três blocos, um embaixo do outro": os três números entram antes, um depois do outro.
    t_tres = p("vai ter três blocos", t0)
    titulo(c, [("Três ", False), ("blocos", True)], t0 + 0.05, t1)
    artes = [("Barco", "veleiro"), ("Luz", "farol-listrado-aceso"), ("Aviso", None)]
    larg = largura_comum(c, ["Barco", "Luz", "Aviso"])
    for k, (t, (rot, arte)) in enumerate(zip(momentos, artes)):
        x = 180 + 350 * k
        num = c.grupo(f"Passo {k + 1}", x + 10, 420, [
            c.rect("degrau", -34, -29, 68, 68, AMARELO_DEGRAU, rx=34), c.rect("disco", -34, -34, 68, 68, AMARELO, rx=34),
            c.texto("número", str(k + 1), 0, 15, 42, TINTA, ancora="middle")], op=0)
        c.nos.append(num)
        c.mostra(num, t_tres + 0.4 * k, t1, pop=True)
        if arte:
            icone(c, rot, x, 450, 280, CARTAO_ESCURO, "#122E57", arte, 230, t + 0.1, t1)
        else:
            cartao_com(c, rot, x, 450, 280, 280, t + 0.1, t1)
            faixa_aviso(c, "Sim", x + 20, 555, 240, [(t + 0.3, "Acendeu!")], t1, h=64, tam=34)
        rotulo(c, rot, rot, x + 140, 800, t + 0.2, t1, estilo="acao", largura=larg)
        if k:
            trilha(c, f"Depois {k}", (x - 60, 590), (x - 35, 575), (x - 10, 590), t, t1, n=3)
    salvar(c, "tres-blocos")

    # 3. O primeiro bloco chama o barco: quando ganhou fica verdadeiro, o barco começa a chegar.
    c, t0, t1 = cena("Ganhou", "O primeiro bloco chama o barco", "o barco começa a chegar.")
    t_ganhou = p("Quem chama o barco é a variável ganhou", t0)
    t_verd = p("quando ganhou fica verdadeiro", t_ganhou)
    t_chega = p("o barco começa a chegar", t_verd)
    titulo(c, [("Chamar o ", False), ("barco", True)], t0 + 0.05, t_ganhou - 0.05)
    titulo(c, [("A variável ", False), ("ganhou", True)], t_ganhou, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave", "barco"))
    barco_chega(painel, t0 + 0.1, t1, t_chega)
    painel.personagem(t0 + 0.1, t1, [(t0, *NA_PORTA)])
    anel(c, "O barco", *painel.ponto(436, 284), 78, t0 + 0.4, t_ganhou)
    caixa = variavel(c, "Código · ganhou", "ganhou", 1065, 500, [], w=390, t0=t_ganhou, t1=t1, cor_nome=TINTA)
    valor_em(caixa, 1065, 500, [(t_ganhou + 0.3, "falso"), (t_verd + 0.4, "verdadeiro")], t1)
    seta(c, "Chama", (1065 - 200, 560), painel.ponto(450, 260), t_chega - 0.2, t1)
    salvar(c, "ganhou")

    # 4. O segundo bloco acende a luz: o farol troca de imagem, sai o apagado e entra o aceso.
    c, t0, t1 = cena("Troca de imagem", "O segundo bloco acende a luz", "entra o farol aceso.")
    t_troca = p("o farol troca de imagem", t0)
    t_sai = p("sai o farol apagado", t_troca)
    t_entra = p("e entra o farol aceso", t_sai)
    titulo(c, [("Acender a ", False), ("luz", True)], t0 + 0.05, t_troca - 0.05)
    titulo(c, [("Troca de ", False), ("imagem", True)], t_troca, t1)
    apagado = figura_solta(c, "Apagado", "farol-listrado-apagado", 640, 610, 520, t0 + 0.1, t1)
    c.trilha(apagado, "x", [(t_sai, apagado["transform"]["x"], SUAVE), (t_sai + 0.6, apagado["transform"]["x"] - 260, None)])
    rotulo(c, "Sai", "Sai", 380, 930, t_sai + 0.3, t1, estilo="termo", largura=largura_comum(c, ["Sai", "Entra"]))
    figura_solta(c, "Aceso", "farol-listrado-aceso", 900, 610, 520, t_entra, t1)
    raios(c, "Aceso", 900, 420, 130, t_entra + 0.3, t1)
    rotulo(c, "Entra", "Entra", 900, 930, t_entra + 0.2, t1, estilo="reacao",
           largura=largura_comum(c, ["Sai", "Entra"]))
    salvar(c, "troca-de-imagem")

    # 5. E quem joga vai saber que deu certo (a fala da Debinha)? Vai: o terceiro bloco é o aviso.
    c, t0, t1 = cena("O aviso", "E quem está jogando vai saber", "o terceiro bloco: o aviso.")
    t_vai = p("Vai, sim", t0)
    t_aviso = p("o terceiro bloco: o aviso", t_vai)
    titulo(c, [("Deu ", False), ("certo", True), ("?", False)], t0 + 0.05, t_vai - 0.05)
    titulo(c, [("O ", False), ("aviso", True)], t_vai, t1)
    # A pergunta é da Debinha, que entra grande à esquerda: o jogo só aparece quando ela sai, no "Vai, sim".
    t_jogo = t_vai - 0.3
    painel = Painel(c, t_jogo, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t_jogo + 0.05, t1, sem=("chave", "farol"))
    painel.figura("Farol aceso", "farol-listrado-aceso", 328, 40, 152, t_jogo + 0.05, t1)
    painel.personagem(t_jogo + 0.05, t1, [(t_jogo, *NA_PORTA)])
    x0, y0, x1, y1 = aviso_jogo(painel, [(t_jogo + 0.05, AVISO_2), (t_aviso, "Você acendeu o farol!")], t1)
    rotulo(c, "Deu certo", "?", 1065, 520, t0 + 0.3, t_vai - 0.05, estilo="escuro", tam="g")
    selo(c, "Vai", 1065, 520, t_vai + 0.2, t1, ok=True, r=56)
    moldura(c, "O aviso", x0 - 8, y0 - 8, x1 + 8, y1 + 8, t_aviso + 0.1, t1)
    salvar(c, "o-aviso")


def chave_em(painel, nome, x, y, t0, t1, arq="chave-dourada"):
    """A chave do jogo no lugar (x, y) do jogo (o canto de cima, como no bloco Criar sprite chave)."""
    return painel.figura(nome, arq, x, y, 32, t0, t1)


def a3p7():
    """Farol A3P7: a lembrança da experiência (x maior para a direita, y maior para baixo, o y começa em zero no
    alto), os três lugares do Passo a passo e os lugares em que a chave some."""
    # 1. Lembra da experiência: x maior leva para a direita; y maior leva para baixo; o y começa em zero no alto.
    c, t0, t1 = cena("x e y", "Lembra da experiência da parte anterior", "vai crescendo para baixo.")
    t_x = p("Um x maior levava a chave", t0)
    t_y = p("E um y maior levava a chave", t_x)
    t_zero = p("o y começa em zero", t_y)
    titulo(c, [("Lembra da ", False), ("experiência", True), ("?", False)], t0 + 0.05, t_x - 0.05)
    titulo(c, [("Para a ", False), ("direita", True)], t_x, t_y - 0.05)
    titulo(c, [("Para ", False), ("baixo", True)], t_y, t_zero - 0.05)
    titulo(c, [("O ", False), ("y", True), (" começa no alto", False)], t_zero, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    k = chave_em(painel, "Chave", 150, 60, t0 + 0.1, t1)
    kx, ky = k["transform"]["x"], k["transform"]["y"]
    c.trilha(k, "x", [(t_x + 0.3, kx, SUAVE), (t_x + 1.3, kx + 110 * painel.s, None)])
    c.trilha(k, "y", [(t_y + 0.3, ky, SUAVE), (t_y + 1.3, ky + 110 * painel.s, None)])
    larg = largura_comum(c, ["x maior", "y maior"], estilo="codigo")
    rotulo(c, "Código · x maior", "x maior", 1065, 470, t_x + 0.2, t1, estilo="codigo", largura=larg)
    seta(c, "Direita", (1065 - 90, 540), (1065 + 90, 540), t_x + 0.4, t1)
    rotulo(c, "Código · y maior", "y maior", 1065, 650, t_y + 0.2, t1, estilo="codigo", largura=larg)
    seta(c, "Baixo", (1065, 700), (1065, 820), t_y + 0.4, t1, cor="#FFFFFF")
    zx, zy = painel.ponto(0, 0)
    zero = c.rect("y zero", zx, zy - 3, 480 * painel.s, 6, AMARELO, op=0)
    c.nos.append(zero)
    c.mostra(zero, t_zero, t1)
    rotulo(c, "Código · y 0", "y 0", zx + 60, zy + 34, t_zero + 0.2, t1, estilo="codigo", tam="p")
    salvar(c, "x-e-y")

    # 2. Os três lugares do Passo a passo: perto da trilha, na parte de baixo e perto da ponte.
    c, t0, t1 = cena("Três lugares", "tem três lugares para experimentar", "y160")
    lugares = [(p("perto da trilha", t0), "Trilha", (211, 53), "211, 53"),
               (p("na parte de baixo", t0), "Embaixo", (160, 250), "160, 250"),
               (p("perto da ponte", t0), "Ponte", (280, 160), "280, 160")]
    titulo(c, [("Três ", False), ("lugares", True)], t0 + 0.05, t1)
    painel = Painel(c, t0 + 0.05, t1, x0=150, y0=300, s=1.5)
    painel.cenario(t0 + 0.1, t1, sem=("chave",))
    painel.personagem(t0 + 0.1, t1, [(t0, *INICIO)])
    larg = largura_comum(c, [r for _, _, _, r in lugares], estilo="codigo")
    for k, (t, nome, (x, y), rot) in enumerate(lugares):
        chave_em(painel, f"Chave · {nome}", x, y, t, t1)
        cx, cy = painel.ponto(x + 16, y + 16)
        anel(c, nome, cx, cy, 44, t + 0.1, t + 1.6, pulsos=1)
        rotulo(c, f"Código · {nome}", rot, 1080, 470 + 150 * k, t + 0.2, t1, estilo="codigo", largura=larg)
        c_ = c.grupo(f"Número {k + 1}", 900, 470 + 150 * k, [
            c.rect("disco", -28, -28, 56, 56, AMARELO, rx=28), c.texto("número", str(k + 1), 0, 13, 36, TINTA,
                                                                      ancora="middle")], op=0)
        c.nos.append(c_)
        c.mostra(c_, t + 0.2, t1, pop=True)
        n_ = c.grupo(f"Número no jogo {k + 1}", cx + 40, cy - 40, [
            c.rect("disco", -26, -26, 52, 52, AMARELO, rx=26), c.texto("número", str(k + 1), 0, 12, 34, TINTA,
                                                                      ancora="middle")], op=0)
        c.nos.append(n_)
        c.mostra(n_, t + 0.2, t1, pop=True)
    salvar(c, "tres-lugares")

    # 3. A chave tem que aparecer inteira: atrás do farol ou do aviso some; em cima do personagem já começa pega.
    c, t0, t1 = cena("Onde não", "Repare se a chave aparece inteira", "do Passo a passo do projeto.")
    t_farol = p("atrás do farol", t0)
    t_aviso = p("ou da faixa do aviso", t_farol)
    t_pers = p("em cima do personagem", t_aviso)
    t_tres = p("escolha um dos três lugares", t_pers)
    titulo(c, [("A chave ", False), ("inteira", True)], t0 + 0.05, t_tres - 0.05)
    titulo(c, [("Um dos ", False), ("três", True)], t_tres, t1)
    casos = [(t_farol, "Atrás do farol", (400, 120)), (t_aviso, "Atrás do aviso", (200, 12)),
             (t_pers, "No personagem", (INICIO[0] + 16, INICIO[1] + 16))]
    for k, (t, nome, (x, y)) in enumerate(casos):
        x0 = 110 + 380 * k
        fim = t_tres - 0.05
        pn = Painel(c, t, fim, x0=x0, y0=420, s=0.75)
        pn.cenario(t + 0.05, None if False else fim, sem=("chave", "farol"))
        if nome != "Atrás do farol":
            pn.figura("Farol", "farol-listrado-apagado", 328, 40, 152, t + 0.05, fim)
        if nome == "Atrás do aviso":
            chave_em(pn, "Chave", x, y, t + 0.05, fim)
            aviso_x, aviso_y = pn.ponto(8, 8)
            faixa = c.rect("Aviso · faixa", aviso_x, aviso_y, 464 * pn.s, 28 * pn.s, "#143d35", rx=4, op=0)
            c.nos.append(faixa)
            c.mostra(faixa, t + 0.05, fim)
        elif nome == "Atrás do farol":
            chave_em(pn, "Chave", x, y, t + 0.05, fim)
            pn.figura("Farol", "farol-listrado-apagado", 328, 40, 152, t + 0.05, fim)
        else:
            chave_em(pn, "Chave", x, y, t + 0.05, fim)
        pn.personagem(t + 0.05, fim, [(t, *INICIO)])
        selo(c, nome, x0 + 360 - 20, 430, t + 0.4, fim, ok=False, r=36)
        rotulo(c, nome, nome, x0 + 180, 750, t + 0.2, fim, estilo="termo", tam="p")
    painel = Painel(c, t_tres, t1, x0=300, y0=360, s=1.3)
    painel.cenario(t_tres + 0.05, t1, sem=("chave",))
    painel.personagem(t_tres + 0.05, t1, [(t_tres, *INICIO)])
    for k, (x, y) in enumerate(((211, 53), (160, 250), (280, 160))):
        chave_em(painel, f"Lugar {k + 1}", x, y, t_tres + 0.2 + 0.2 * k, t1)
    selo(c, "Três lugares", 1000, 380, t_tres + 0.6, t1, ok=True)
    salvar(c, "onde-nao")


# ── Aula 4 (certificado) ───────────────────────────────────────────────────────────────────────────────────
# O jogo da demonstração (gravado na conta de ensaio do Dia 3): a noite na ilha, o pirata, a chave de estrela embaixo,
# o farol de pedra e o barco pirata; os avisos são os que a criança escreveu na Aula 3.
DEMO = {"fundo": "noite-na-ilha", "personagem": "pirata", "chave": "chave-de-estrela", "farol": "farol-de-pedra",
        "barco": "barco-pirata"}
CHAVE_DEMO = (160, 250)
NA_CHAVE_DEMO = (144, 222)


def anda_figura(painel, arq, t0, t1, caminho, nome="Personagem"):
    """Como Painel.personagem, com outra arte: visível de t0 a t1, andando pelos pontos [(t, x, y), ...] do jogo,
    com um pulinho a cada passo."""
    c, w = painel.c, 64
    g = painel.figura(nome, arq, caminho[0][1], caminho[0][2], w, None, None)
    lado = w * painel.s * painel.amplia
    chx, chy = [], []
    for k, (t, px, py) in enumerate(caminho):
        cx, cy = painel.ponto(px + w / 2, py + w / 2)
        chx.append((t, cx - lado / 2, None))
        chy.append((t, cy - lado / 2, None))
        if k + 1 < len(caminho):
            t2, qx, qy = caminho[k + 1]
            if (qx, qy) != (px, py):
                _, cy2 = painel.ponto(qx + w / 2, qy + w / 2)
                passos = max(1, int((t2 - t) / 0.25))
                for j in range(1, passos):
                    u = j / passos
                    chy.append((t + (t2 - t) * u, cy + (cy2 - cy) * u - lado / 2 - (8 if j % 2 else 0), None))
    c.trilha(g, "x", chx)
    c.trilha(g, "y", chy)
    c.mostra(g, t0, t1)
    return g


def a4p2():
    """Farol A4P2, o fim do curso: o jogo da demonstração do jeito que a criança escolheu, jogado na fala (o
    personagem anda, pega a chave e a memória vira verdadeiro, o farol acende e o barco chega), as três regras que ela
    programou numa coluna e, no "quem montou foi você", o Zappy comemorando."""
    c, t0, t1 = cena("O seu jogo", "Olha só o seu jogo", "Parabéns!")
    t_jeito = p("do jeito que você escolheu", t0)
    t_prog = p("E olha o que você programou", t_jeito)
    t_anda = p("o personagem que anda", t_prog)
    t_mem = p("a memória da chave", t_anda)
    t_farol = p("e o farol que só acende com a chave", t_mem)
    t_regras = p("São essas regras", t_farol)
    t_voce = p("e quem montou foi você", t_regras)
    t_parab = p("Parabéns", t_voce)
    titulo(c, [("O seu ", False), ("jogo", True)], t0 + 0.05, t_prog - 0.05)
    titulo(c, [("O que você ", False), ("programou", True)], t_prog, t_regras - 0.05)
    titulo(c, [("As suas ", False), ("regras", True)], t_regras, t_voce - 0.05)
    titulo(c, [("Foi ", False), ("você", True), ("!", False)], t_voce, t_parab - 0.05)
    titulo(c, [("Parabéns", True), ("!", False)], t_parab, t1)

    # O jogo, grande à esquerda, com as artes que a criança escolheu.
    s_, x0, y0 = 1.5, 110, 300
    painel, figs = painel_versao(c, t0 + 0.05, t1, x0, y0, s_, fundo=DEMO["fundo"], personagem=DEMO["personagem"],
                                 farol=f"{DEMO['farol']}-apagado", barco=DEMO["barco"], chave_arte=DEMO["chave"])
    # painel_versao põe a chave e o personagem nos lugares de sempre: no jogo da demonstração a chave está embaixo, e o
    # personagem anda. Os dois saem dali e entram aqui.
    for nome in ("Chave", "Personagem"):
        c.nos.remove(figs[nome])
        c.trilhas = [t for t in c.trilhas if t["targetId"] != figs[nome]["id"]]
    # "do jeito que você escolheu": um anel em cada escolha, uma de cada vez.
    escolhas = [("Personagem", (INICIO[0] + 32, INICIO[1] + 32), 62), ("Chave", (CHAVE_DEMO[0] + 16, CHAVE_DEMO[1] + 16), 40),
                ("Farol", (404, 116), 92), ("Barco", (436, 284), 64)]
    for k, (nome, (gx, gy), r) in enumerate(escolhas):
        ta = t_jeito + 0.1 + 0.35 * k
        anel(c, f"Escolha · {nome}", *painel.ponto(gx, gy), r, ta, min(ta + 1.2, t_prog - 0.05), pulsos=1)

    # O jogo jogado: anda até a chave, pega (a memória vira verdadeiro), vai até a porta, o farol acende, o barco vem.
    chega_chave = max(t_anda + 1.6, t_mem - 0.1)
    t_pega = chega_chave
    t_porta = max(t_farol + 1.4, t_pega + 1.8)
    meio = t_anda + (chega_chave - t_anda) * 0.55
    caminho = ([(t0, *INICIO), (t_anda, *INICIO)] + anda(t_anda, meio, INICIO, (128, 141))[1:]
               + anda(meio, chega_chave, (128, 141), NA_CHAVE_DEMO)[1:]
               + [(t_farol - 0.6, *NA_CHAVE_DEMO)] + anda(t_farol - 0.6, t_farol + 0.2, NA_CHAVE_DEMO, (150, 150))[1:]
               + anda(t_farol + 0.2, t_porta, (150, 150), NA_PORTA)[1:])
    anda_figura(painel, DEMO["personagem"], t0 + 0.1, t1, caminho)
    k_ = painel.figura("Chave", DEMO["chave"], *CHAVE_DEMO, 32, None, None)
    e = k_["transform"]["sx"]
    kx, ky = k_["transform"]["x"], k_["transform"]["y"]
    c.trilha(k_, "opacity", [(t0 + 0.09, 0, None), (t0 + 0.1, 0, None), (t0 + 0.38, 100, None), (t_pega + 0.1, 100, None),
                             (t_pega + 0.4, 0, None)])
    for prop, a, b in (("sx", e, 1.6 * e), ("sy", e, 1.6 * e), ("y", ky, ky - 70)):
        c.trilha(k_, prop, [(t_pega, a, SUAVE), (t_pega + 0.4, b, None)])
    raios(c, "Pegou", *painel.ponto(CHAVE_DEMO[0] + 16, CHAVE_DEMO[1] + 16), 54, t_pega, t_pega + 1.6)
    # O farol de pedra aceso por cima do apagado na chegada à porta, e o barco vindo.
    aceso = painel.figura("Farol aceso", f"{DEMO['farol']}-aceso", 328, 40, 152, None, None)
    c.trilha(aceso, "opacity", [(t_porta - 0.01, 0, None), (t_porta, 100, None), (t1 - 0.28, 100, None), (t1, 0, None)])
    raios(c, "Acendeu", *painel.ponto(404, 70), 70, t_porta, min(t1, t_porta + 2.0))
    barco = figs["Barco"]
    bx, by = barco["transform"]["x"], barco["transform"]["y"]
    c.trilha(barco, "x", [(t_porta + 0.4, bx, SUAVE), (t_porta + 2.6, bx + (318 - 392) * s_, None)])
    c.trilha(barco, "y", [(t_porta + 0.4, by, SUAVE), (t_porta + 2.6, by + (246 - 240) * s_, None)])
    faixa_aviso(c, "Jogo", x0 + 8 * s_, y0 + 8 * s_, 464 * s_, [(t0 + 0.1, "Ache a chave da ilha!"),
                                                                 (t_pega, "Chave na mão! Siga até o farol."),
                                                                 (t_porta, "Luz acesa! Lá vem o barco!")],
                t1, h=62, tam=30)

    # As três regras, uma por linha na coluna da direita, cada uma na palavra dela.
    fim_regras = t_voce - 0.05
    tecla(c, "Anda", 880, 320, 110, True, t_anda, fim_regras)
    temchave(c, 1090, 610, [(t_mem + 0.3, "falso"), (t_pega, "verdadeiro")], t_mem, fim_regras, w=390)
    figura_solta(c, "Regra · farol aceso", f"{DEMO['farol']}-aceso", 935, 830, 210, t_farol, fim_regras)
    larg = largura_comum(c, ["Anda", "Acende"])
    rotulo(c, "Anda", "Anda", 1150, 375, t_anda + 0.2, fim_regras, estilo="acao", largura=larg)
    rotulo(c, "Acende", "Acende", 1150, 830, t_farol + 0.2, fim_regras, estilo="reacao", largura=larg)
    moldura(c, "As regras", 856, 292, 1304, 950, t_regras + 0.1, fim_regras)
    # Foi você: o Zappy comemora no lugar das regras, com raios, até o "Parabéns".
    zappy_vivo(c, "celebrando", 920, 400, 360, t_voce, t1)
    raios(c, "Foi você", 1052, 580, 170, t_voce + 0.2, t1, n=14, comp=34)
    salvar(c, "o-seu-jogo")


PARTES = {(4, 2): a4p2, (1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5, (1, 6): a1p6, (2, 1): a2p1, (2, 2): a2p2, (2, 3): a2p3, (2, 4): a2p4,
          (3, 1): a3p1, (3, 2): a3p2, (3, 3): a3p3, (3, 4): a3p4, (3, 5): a3p5, (3, 6): a3p6,
          (3, 7): a3p7, (3, 8): a3p8}
PARTES[(AULA, PARTE)]()
