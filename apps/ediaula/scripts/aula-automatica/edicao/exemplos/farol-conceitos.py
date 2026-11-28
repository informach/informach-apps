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
from moedas_cena import Painel  # noqa: E402
from tempos_da_voz import Voz  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402

AULA, PARTE = int(sys.argv[1]), int(sys.argv[2])
BASE, BLOCOS, SAIDA = sys.argv[3:6]
voz = Voz.da_parte("farol", AULA, PARTE)
fim_anterior = 0.0
numero = 0
FUNDO = "fundo-farol"
# A capa cobre os primeiros 3 s; a cena começa no fim dela.
FIM_DA_CAPA = 3.0
# O personagem no jogo: (x, y) do canto de cima do sprite de 64 px no palco de 480 x 360.
INICIO = (21, 141)
CHAVE = (211, 53)


def cena(nome, comeco, final):
    global fim_anterior
    t0, t1 = voz.trecho(comeco, final, depois=fim_anterior)
    t0 = max(t0, FIM_DA_CAPA)
    # Menos de 1,5 s de tela entre duas cenas vira uma piscada: a cena começa onde a anterior acaba.
    if fim_anterior and 0 < t0 - fim_anterior < 1.5:
        t0 = fim_anterior
    fim_anterior = t1
    return Cena(f"Conceito · {nome}", t0, t1, BASE, BLOCOS, SAIDA, fundo=FUNDO), t0, t1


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


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5, (1, 6): a1p6}
PARTES[(AULA, PARTE)]()
