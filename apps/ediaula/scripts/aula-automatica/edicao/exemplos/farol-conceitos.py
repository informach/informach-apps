"""Cenas de conceito de A Chave do Farol no kit aprovado (28/11/2026), o modelo do Cadê Todo Mundo: o fundo do curso
(artes/fundo-farol.png, a "Paisagem verde com farol e veleiro" que a Helena mandou), título solto com marca-texto,
cada coisa na palavra da fala, o Zappy de verdade e o jogo 2D desenhado com as artes do projeto do Estúdio do curso
(edicao/artes_do_projeto.py sobre docs/aulas-interativas/faisca/desafio-primeiro-jogo/projeto-final.szproject.json,
na pasta de blocos de cada parte), pela classe Painel de moedas_cena (o mesmo jogo do Farol 2D: personagem em
(21, 141), chave em (211, 53), farol em (328, 40) e veleiro em (392, 240), no palco de 480 x 360).

Uso: farol-conceitos.py <aula> <parte> <base.edisvg> <pasta dos blocos> <pasta de saída (pecas da parte)>
"""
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


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5, (1, 6): a1p6, (2, 1): a2p1, (2, 2): a2p2, (2, 3): a2p3, (2, 4): a2p4}
PARTES[(AULA, PARTE)]()
