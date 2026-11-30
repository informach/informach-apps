"""Cenas de Moedas no caminho, Aula 1 (o Farol 2D), no kit aprovado (29/11/2026), o molde do Jardim e da Ilha:
o fundo do curso (a ilha em silhueta dourada que a Helena mandou, artes/fundo-moedas.png), título solto com
marca-texto, cada coisa na palavra da fala, o Zappy de verdade e o jogo 2D desenhado com as artes do projeto do
curso (moedas_cena.Painel: a praia, o aventureiro, as moedas, o baú que abre, o placar e o aviso). Substitui, na
Aula 1 e na Aula 2 (a ilha em 3D: o chão de grama escura e os renders de moedas-render-modelos.py), as cenas
de moedas-conceitos.py (27/11).

A Parte 3 é a da experiência: toda em animação, menos os gestos do fim (ampliar a experiência, apontar o Zappy,
Próxima parte). A Parte 2 (o Passo a passo) tem gesto em toda frase e fica na tela, sem cena. O cofrinho da Parte 3
é um porquinho desenhado aqui (o roteiro pede o Zappy deixando uma moeda cair nele, de 3 para 4) e as plaquinhas
"pelo menos 5" e "exatamente 5" voltam na Parte 7, como o roteiro pede.

Debinha (Partes 1, 3, 4 e 7): enquanto ela fala, grande à esquerda (até x ~900), a cena usa só a coluna da direita
(x ~1100), sem título, junto com a cena da fala seguinte (sozinha, a coluna reprova no "quadro vazio").

Uso: moedas-no-caminho-conceitos.py <aula> <parte> <base.edisvg> <pasta dos blocos> <pasta de saída (pecas)>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from edisvg_cena import BRANCO, NOITE, SUAVE, TINTA, VERDE, Cena, nid  # noqa: E402
from ilha_cena import aperta, chao, tecla, variavel  # noqa: E402
from kit_cena import balao_fala, cartao, largura_comum, moldura, raios, rotulo, selo, seta, titulo  # noqa: E402
from moedas_cena import MOEDAS_2D, Painel, aviso, bau, esc, moeda, personagem, placar, vaga, vis  # noqa: E402
from tempos_da_voz import Voz  # noqa: E402
from zappy_kit import zappy_vivo  # noqa: E402

AULA, PARTE = int(sys.argv[1]), int(sys.argv[2])
BASE, BLOCOS, SAIDA = sys.argv[3:6]
voz = Voz.da_parte("moedas", AULA, PARTE)
fim_anterior = 0.0
numero = 0
inicio_na_voz = inicio_na_tela = 0.0
FUNDO = "fundo-moedas"
FIM_DA_CAPA = 3.0
COLUNA = 1100
# O jogo 2D: grande (a cena inteira) e pequeno (com a variável ao lado, em x ~1110).
GRANDE = dict(x0=170, y0=300, s=2.0, amplia=1.5)
PEQUENO = dict(x0=120, y0=330, s=1.6, amplia=1.6)
DIREITA = 1110
TRILHA_Y = 141
PASSO_MOEDA = [60, 115, 170, 225, 297]
ROSA, ROSA_ESCURO = "#F49AB8", "#D9688F"
MADEIRA, MADEIRA_ESCURA = "#8A5A2B", "#5E3C1B"


def cena(nome, comeco, final, colar=False, recua=0.0):
    global fim_anterior, inicio_na_voz, inicio_na_tela
    t0, t1 = voz.trecho(comeco, final, depois=fim_anterior)
    inicio_na_voz = t0
    t0 = max(t0 - recua, FIM_DA_CAPA)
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


def em_cartao(c, nome, arq, cx, cy, lado, t0, t1):
    """Uma arte do jogo num cartão branco, centrada em (cx, cy): o baú marrom sumia no fundo dourado (contraste
    abaixo de 1,5 em 61% dele)."""
    _, pw, ph = c.imagem(arq)
    s = lado / pw
    g, _ = c.bloco(arq, cx - lado / 2, cy - ph * s / 2, s, fundo=BRANCO, pad=14)
    g["name"] = nome
    c.mostra(g, t0, t1, pop=True)
    return g


def caixa_var(c, nome, rot, cx, cy, valores, t0, t1, w=400):
    """A variável desenhada (aba laranja com o nome, o valor dentro). valores = [(t, texto), ...]. O nome e os
    valores são do código: os nós vão como "Código", que pode começar com minúscula."""
    g = variavel(c, f"Código · {nome}", rot, cx, cy, [], w=w, t0=t0, t1=t1, cor_nome=TINTA)
    for k, (t, texto) in enumerate(valores):
        fim = valores[k + 1][0] if k + 1 < len(valores) else t1 - 0.12
        v = c.texto(f"Código · {nome} · valor {k + 1}", texto, cx, cy + 22, 64, TINTA, ancora="middle", op=0)
        c.nos.append(v)
        c.mostra(v, t, fim, pop=True)
    return g


def caminhada(t0, t1, ate=5, volta=False):
    """Os pontos do personagem pela trilha de t0 a t1, pegando as `ate` primeiras moedas; os segundos em que passa
    por cada uma. volta: depois, volta ao começo pela mesma linha."""
    xs = [21] + PASSO_MOEDA[:ate]
    ida = t1 - t0 if not volta else (t1 - t0) * 0.6
    pts = [(t0 + ida * k / (len(xs) - 1), x, TRILHA_Y) for k, x in enumerate(xs)]
    pegas = [t for t, _, _ in pts[1:]]
    if volta:
        pts.append((t1, 21, TRILHA_Y))
    return pts, pegas


def porquinho(c, cx, cy, s, t0, t1):
    """O cofrinho de porquinho, desenhado: o corpo rosa, o focinho, a orelha, as patas e a fenda escura em cima.
    (cx, cy) é o meio do corpo. Devolve o grupo; o número vai num nó à parte."""
    filhos = [
        c.rect("pata 1", -120, 70, 50, 80, ROSA_ESCURO, rx=18), c.rect("pata 2", 70, 70, 50, 80, ROSA_ESCURO, rx=18),
        c.poly("orelha", [(-90, -110), (-40, -150), (-30, -90)], ROSA_ESCURO),
        c.rect("corpo", -190, -120, 380, 240, ROSA, rx=120),
        c.rect("focinho", 150, -40, 90, 80, ROSA_ESCURO, rx=40),
        c.rect("narina 1", 175, -15, 14, 26, NOITE, rx=7), c.rect("narina 2", 205, -15, 14, 26, NOITE, rx=7),
        c.rect("olho", 90, -60, 22, 22, NOITE, rx=11),
        c.rect("fenda", -60, -128, 120, 22, NOITE, rx=11),
    ]
    g = c.grupo("Cofrinho", cx, cy, filhos, op=0, s=s)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def plaquinha(c, nome, texto, cx, cy, t0, t1, w=420):
    """Uma plaquinha de madeira num poste, com o texto em branco."""
    filhos = [c.rect("poste", -16, 40, 32, 130, MADEIRA_ESCURA, rx=8),
              c.rect("degrau", -w / 2, -54, w, 112, MADEIRA_ESCURA, rx=22),
              c.rect("tábua", -w / 2, -60, w, 112, MADEIRA, rx=22),
              c.texto("texto", texto, 0, 14, 44, BRANCO, ancora="middle")]
    g = c.grupo(f"Rótulo · plaquinha {nome}", cx, cy, filhos, op=0)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def maior_ou_igual(c, cx, cy, t0, t1, s=1.0):
    """O sinal de maior ou igual desenhado (o "≥" pode não estar nas fontes da aula)."""
    g = c.grupo("Maior ou igual", cx, cy, [
        c.poly("maior", [(-60, -70), (50, -20), (-60, 30), (-60, 6), (14, -20), (-60, -46)], BRANCO),
        c.rect("tracinho", -60, 52, 110, 22, BRANCO, rx=8)], op=0, s=s)
    c.nos.append(g)
    c.mostra(g, t0, t1, pop=True)
    return g


def zona_moedas(c, painel, t0, t1):
    """O grupo das moedas: uma linha tracejada amarela em volta das moedas da trilha e da de cima."""
    x0, y0 = painel.ponto(80, 50)
    x1, y1 = painel.ponto(372, 205)
    g = c.rect("Grupo das moedas", x0, y0, x1 - x0, y1 - y0, "none", rx=40, stroke="#FFC83D", sw=8, op=0)
    g["attrs"]["stroke-dasharray"] = "26 16"
    c.nos.append(g)
    vis(c, g, [(t0, t1)])
    return g


def tela_painel(painel, x, y):
    return painel.ponto(x, y)


# ── Aula 1 ─────────────────────────────────────────────────────────────────────────────────────────────────


def a1p1():
    """Moedas A1P1: o título sobre o jogo pronto (o roteiro pede), a pergunta da Debinha e a tecla R."""
    # 1. Moedas no caminho: o caminho do Farol com a chave, as seis moedas e o baú escondido.
    c, t0, t1 = cena("Moedas no caminho", "O caminho do Farol ganhou moedas", "escondido no gramado.")
    t_chave = p("atrás da chave", t0)
    t_seis = p("moedas pelo caminho", t_chave) - 0.6
    t_bau = p("e um baú", t_seis)
    titulo(c, [("Moedas no ", False), ("caminho", True)], t0 + 0.05, t1)
    pn = Painel(c, t0 + 0.05, t1, **GRANDE)
    pn.cenario(t0 + 0.15, t1)
    pn.personagem(t0 + 0.2, t1, [(t0, 21, TRILHA_Y)])
    cx, cy = pn.ponto(227, 69)
    moldura(c, "Chave", cx - 60, cy - 60, cx + 60, cy + 60, t_chave, t_seis - 0.1, piscadas=2)
    for k in range(6):
        pn.moeda(k, t_seis + 0.15 * k, t1)
    pn.bau(t_bau + 0.1, t1)
    bx, by = pn.ponto(52, 294)
    moldura(c, "Baú", bx - 80, by - 80, bx + 80, by + 80, t_bau + 0.3, t1, piscadas=2)
    salvar(c, "moedas-no-caminho")

    # 2. A pergunta da Debinha (quantas moedas o baú pede?), na coluna da direita e sem título; depois, isso a
    # criança descobre jogando. Acaba antes do "Repare também no aviso" (gesto na tela).
    c, t0, t1 = cena("Quantas?", "será que o baú pede", "para você descobrir.", recua=0.9)
    t_deixo = p("Isso eu deixo", t0)
    em_cartao(c, "Baú · Debinha", "bau-fechado", COLUNA, 560, 340, t0 + 0.1, t_deixo - 0.05)
    for k, x in enumerate((990, 1100, 1210)):
        figura_solta(c, f"Moeda {k + 1} · Debinha", "moeda", x, 840, 110, t0 + 0.4 + 0.15 * k, t_deixo - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 360, t0 + 0.9, t_deixo - 0.05, estilo="escuro", tam="g")
    t0 = t_deixo
    titulo(c, [("Descubra ", False), ("jogando", True)], t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 160, 400, 380, t0 + 0.1, t1)
    em_cartao(c, "Baú · descubra", "bau-fechado", 820, 680, 460, t0 + 0.15, t1)
    rotulo(c, "Dúvida · descubra", "?", 1060, 430, t0 + 0.3, t1, estilo="escuro", tam="g")
    salvar(c, "quantas")

    # 3. Outra partida: a tecla R; o personagem volta ao começo e a moeda volta para o caminho.
    c, t0, t1 = cena("Outra partida", "Para começar outra partida", "toque na tecla R.")
    t_r = p("tecla R", t0)
    titulo(c, [("Outra ", False), ("partida", True)], t0 + 0.05, t1)
    pn = Painel(c, t0 + 0.05, t1, **GRANDE)
    pn.cenario(t0 + 0.15, t1)
    pn.bau(t0 + 0.15, t1)
    for k in range(1, 6):
        pn.moeda(k, t0 + 0.2, t1)
    pn.moeda(0, t_r + 0.4, t1)
    pn.personagem(t0 + 0.2, t1, [(t0, 70, TRILHA_Y), (t_r + 0.15, 70, TRILHA_Y), (t_r + 0.5, 21, TRILHA_Y)])
    r = tecla(c, "Tecla R", 1225, 620, rotulo="R", s=1.5, cor="#7A4A16")
    c.mostra(r, t0 + 0.3, t1)
    aperta(c, r, [t_r + 0.05], s=1.5)
    moldura(c, "Tecla R", 1225 - 84, 620 - 80, 1225 + 84, 620 + 80, t_r - 0.05, t1, piscadas=1)
    salvar(c, "outra-partida")


def a1p2():
    """Moedas A1P2: o Passo a passo do projeto tem gesto em toda frase (o livro, as páginas, Baixar): fica na tela."""


def a1p3():
    """Moedas A1P3, a parte da experiência: toda em animação até o convite (o jogo conta, a variável, o cofrinho
    com o Zappy, a pergunta do baú com as duas plaquinhas, a pergunta da Debinha e o que investigar)."""
    # 1. O jogo conta: o personagem pega três moedas e a variável moedas conta 0, 1, 2, 3.
    c, t0, t1 = cena("O jogo conta", "Para saber quantas moedas", "durante a partida.")
    t_var = p("Ele anota essa conta", t0)
    t_muda = p("que pode mudar", t_var)
    titulo(c, [("O jogo ", False), ("conta", True)], t0 + 0.05, t_var - 0.05)
    titulo(c, [("Uma ", False), ("variável", True)], t_var, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.15, t1)
    pts, pegas = caminhada(t0 + 0.6, min(t0 + 4.2, t1 - 0.6), ate=3)
    pn.personagem(t0 + 0.2, t1, pts)
    for k in range(6):
        pn.moeda(k, t0 + 0.2, t1, t_pega=pegas[k] if k < 3 else None)
    caixa_var(c, "moedas", "moedas", DIREITA, 640, [(t0 + 0.5, "0")] + [(t + 0.1, str(k + 1)) for k, t in
                                                                      enumerate(pegas)], t0 + 0.3, t1, w=320)
    moldura(c, "Variável", DIREITA - 176, 640 - 150, DIREITA + 176, 640 + 92, t_var + 0.1, t_muda + 0.8, piscadas=2)
    salvar(c, "o-jogo-conta")

    # 2. O cofrinho: o Zappy deixa uma moeda cair e o número passa de 3 para 4; no jogo, o cofrinho é a variável
    # moedas, que começa em zero.
    c, t0, t1 = cena("O cofrinho", "Sabe quando você guarda moedas", "ela está em zero.")
    t_cada = p("Cada moeda que cai", t0)
    t_jogo = p("No seu jogo, o cofrinho", t_cada)
    t_zero = p("Quando a partida começa", t_jogo)
    titulo(c, [("O ", False), ("cofrinho", True)], t0 + 0.05, t_jogo - 0.05)
    titulo(c, [("A variável ", False), ("moedas", True)], t_jogo, t1)
    zappy_vivo(c, "celebrando", 140, 340, 300, t0 + 0.1, t_jogo - 0.05)
    porquinho(c, 720, 760, 1.15, t0 + 0.2, t_jogo - 0.05)
    t_cai = max(t0 + 1.2, t_cada - 0.2)
    m = figura_solta(c, "Moeda caindo", "moeda", 720, 420, 130, t_cai - 0.3, t_cai + 0.75, pop=False)
    my = m["transform"]["y"]
    c.trilha(m, "y", [(t_cai, my, SUAVE), (t_cai + 0.7, my + 170, None)])
    for k, (a, b, texto) in enumerate(((t0 + 0.3, t_cai + 0.7, "3"), (t_cai + 0.7, t_jogo - 0.12, "4"))):
        n = c.texto(f"Rótulo · cofrinho {texto}", texto, 690, 810, 110, TINTA, ancora="middle", op=0)
        c.nos.append(n)
        c.mostra(n, a, b, pop=True)
    raios(c, "Mais uma", 720, 760, 260, t_cai + 0.75, t_jogo - 0.05, n=12)
    caixa_var(c, "moedas", "moedas", 640, 620, [(t_jogo + 0.2, "4"), (t_zero + 0.1, "0")], t_jogo, t1, w=520)
    rotulo(c, "Começo", "A partida começa", 640, 860, t_zero, t1, estilo="reacao")
    salvar(c, "o-cofrinho")

    # 3. A pergunta do baú (tem moedas suficientes?) e os dois jeitos de perguntar, nas plaquinhas.
    c, t0, t1 = cena("A pergunta do baú", "E o baú faz uma pergunta", "moedas é exatamente", colar=True)
    t_confere = p("como quando você confere", t0)
    t_dois = p("Só que dá para perguntar", t_confere)
    t_pm = p("pelo menos", t_dois)
    t_ex = p("exatamente", t_pm)
    t1 = t1 + 0.6  # o "cinco" do fim (a transcrição escreve 5)
    titulo(c, [("A pergunta do ", False), ("baú", True)], t0 + 0.05, t_dois - 0.05)
    titulo(c, [("Dois ", False), ("jeitos", True)], t_dois, t1)
    em_cartao(c, "Baú", "bau-fechado", 330, 720, 380, t0 + 0.15, t1)
    balao_fala(c, "Pergunta do baú", "Tem moedas suficientes?", (420, 560), t0 + 0.5, t_dois - 0.05, tam=40, maxw=420)
    # "como quando você confere se tem moedas suficientes": as moedas aparecem ao lado do baú, uma por uma.
    for k in range(4):
        figura_solta(c, f"Moeda conferida {k + 1}", "moeda", 560 + 90 * (k % 2), 880 - 90 * (k // 2), 100,
                     t_confere + 0.25 * k, t_dois - 0.05)
    plaquinha(c, "pelo menos", "Pelo menos 5", 900, 470, t_pm, t1)
    plaquinha(c, "exatamente", "Exatamente 5", 900, 760, t_ex, t1)
    salvar(c, "a-pergunta-do-bau")

    # 4. A pergunta da Debinha (a moeda pega conta de novo?), na coluna da direita e sem título; depois, "O que
    # você acha?". Acaba antes do "Isso você vai testar" (ampliar a experiência na tela).
    c, t0, t1 = cena("Conta de novo?", "o personagem voltar ao lugar", "O que você acha?", recua=0.6)
    t_acha = p("O que você acha", t0)
    figura_solta(c, "Personagem · Debinha", "aventureiro", 1000, 520, 360, t0 + 0.1, t_acha - 0.05)
    seta(c, "Volta", (1080, 700), (1170, 760), t0 + 0.4, t_acha - 0.05)
    vaga = c.rect("Vaga · Debinha", 1150, 740, 120, 120, "none", rx=60, stroke=BRANCO, sw=6, op=0)
    vaga["attrs"]["stroke-dasharray"] = "14 10"
    c.nos.append(vaga)
    c.mostra(vaga, t0 + 0.6, t_acha - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 380, t0 + 1.0, t_acha - 0.05, estilo="escuro", tam="g")
    moldura(c, "Vaga", 1135, 725, 1285, 875, t0 + 2.4, t_acha - 0.05, piscadas=3)
    t0 = t_acha
    titulo(c, [("O que você ", False), ("acha?", True)], t0 + 0.05, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.1, t1)
    for k in range(2):
        pn.vaga(k, t0 + 0.15, t1)
    for k in range(2, 6):
        pn.moeda(k, t0 + 0.15, t1)
    pn.personagem(t0 + 0.1, t1, [(t0 + 0.2, 140, TRILHA_Y), (t1 - 0.2, 60, TRILHA_Y)])
    caixa_var(c, "moedas", "moedas", DIREITA, 640, [(t0 + 0.3, "2")], t0 + 0.2, t1, w=320)
    rotulo(c, "Dúvida · acha", "?", DIREITA, 860, t0 + 0.5, t1, estilo="escuro", tam="g")
    salvar(c, "conta-de-novo")

    # 5. O que investigar: quando moedas muda, quando continua igual e o que o baú responde. Acaba antes do "O
    # Zappy vai te mostrando" (apontar o Zappy na tela).
    c, t0, t1 = cena("Investigar", "Agora você vai investigar", "com cada pergunta.")
    t_igual = p("quando continua igual", t0)
    t_bau = p("e o que o baú responde", t_igual)
    titulo(c, [("Investigue", True)], t0 + 0.05, t1)
    larg = largura_comum(c, ["Quando muda", "Quando fica igual", "O baú responde"])
    for k, (t, texto) in enumerate(((t0 + 0.6, "Quando muda"), (t_igual, "Quando fica igual"),
                                    (t_bau, "O baú responde"))):
        y = 430 + 190 * k
        cartao(c, f"Investigar {k + 1}", 120, y - 80, 560, y + 80, t, t1)
        rotulo(c, f"Investigar {k + 1}", texto, 760 + larg / 2 - 40, y, t + 0.1, t1, estilo="termo", largura=larg)
    # Quando muda: 2 vira 3. Quando fica igual: 3 continua 3. O baú responde: o baú e a dúvida.
    for k, (t, de, para, estilo) in enumerate(((t0 + 0.7, "2", "3", "acao"), (t_igual + 0.1, "3", "3", "termo"))):
        y = 430 + 190 * k
        rotulo(c, f"Antes {k + 1}", de, 215, y, t, t1, estilo="termo")
        seta(c, f"Muda {k + 1}", (312, y), (352, y), t + 0.3, t1)
        rotulo(c, f"Depois {k + 1}", para, 450, y, t + 0.6, t1, estilo=estilo)
    em_cartao(c, "Baú · investigar", "bau-fechado", 270, 810, 130, t_bau + 0.1, t1)
    rotulo(c, "Dúvida · baú", "?", 450, 810, t_bau + 0.3, t1, estilo="escuro")
    salvar(c, "investigar")


def a1p4():
    """Moedas A1P4: o cofrinho no jogo (nasce em Ao iniciar, no começo da partida) e a pergunta da Debinha (por
    que começa em zero), com o número que ainda não aparece."""
    c, t0, t1 = cena("O cofrinho no jogo", "Lembra da experiência da parte anterior", "quando a partida começa.")
    t_agora = p("Agora a gente vai criar", t0)
    t_comeco = p("O jogo precisa do cofrinho", t_agora)
    t_area = p("Por isso, ele nasce na área", t_comeco)
    titulo(c, [("Lembra da ", False), ("experiência?", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("O cofrinho no seu ", False), ("jogo", True)], t_agora, t_area - 0.05)
    titulo(c, [("Ao ", False), ("iniciar", True)], t_area, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.1, t1)
    pts, pegas = caminhada(t0 + 0.6, min(t0 + 3.0, t_agora - 0.3), ate=2)
    pn.personagem(t0 + 0.1, t1, pts + [(t_comeco, 21, TRILHA_Y)])
    for k in range(6):
        pn.moeda(k, t0 + 0.15, t_comeco if k < 2 else t1, t_pega=pegas[k] if k < 2 else None)
    for k in range(2):
        pn.moeda(k, t_comeco + 0.1, t1)
    caixa_var(c, "moedas", "moedas", DIREITA, 560, [(t0 + 0.4, "0")] + [(t + 0.1, str(k + 1)) for k, t in
                                                                      enumerate(pegas)] + [(t_comeco + 0.1, "0")],
              t0 + 0.3, t1, w=320)
    rotulo(c, "Começo", "Começo da partida", DIREITA, 800, t_comeco + 0.3, t1, estilo="reacao", largura=380)
    # "que tem o que o jogo prepara quando a partida começa": a variável pisca, preparada no começo.
    moldura(c, "Preparada", DIREITA - 176, 560 - 150, DIREITA + 176, 560 + 92, p("o jogo prepara", t_area), t1,
            piscadas=3)
    salvar(c, "o-cofrinho-no-jogo")

    c, t0, t1 = cena("Começa em zero", "Por que o cofrinho começa", "daqui a duas partes.", recua=0.3)
    t_porque = p("Porque, no começo da partida", t0)
    t_jogando = p("Jogando, você ainda não vê", t_porque)
    figura_solta(c, "Moeda · Debinha", "moeda", 1100, 470, 200, t0 + 0.1, t_porque - 0.05)
    caixa_var(c, "debinha", "moedas", 1100, 760, [(t0 + 0.4, "0")], t0 + 0.2, t_porque - 0.05, w=340)
    rotulo(c, "Dúvida", "?", 1195, 470, t0 + 0.8, t_porque - 0.05, estilo="escuro", tam="g")
    t0 = t_porque
    titulo(c, [("Nenhuma moeda ", False), ("ainda", True)], t0 + 0.05, t_jogando - 0.05)
    titulo(c, [("Ainda não ", False), ("aparece", True)], t_jogando, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.1, t1)
    pn.personagem(t0 + 0.1, t1, [(t0, 21, TRILHA_Y)])
    for k in range(6):
        pn.moeda(k, t0 + 0.15 + 0.08 * k, t1)
    pn.bau(t0 + 0.2, t1)
    caixa_var(c, "moedas", "moedas", DIREITA, 640, [(t0 + 0.3, "0")], t0 + 0.2, t1, w=320)
    # O canto do placar no jogo, ainda vazio: a moldura tracejada com o "?".
    x0, y0 = pn.ponto(8, 38)
    x1, y1 = pn.ponto(110, 78)
    vazio = c.rect("Placar vazio", x0, y0, x1 - x0, y1 - y0, "none", rx=16, stroke=BRANCO, sw=5, op=0)
    vazio["attrs"]["stroke-dasharray"] = "14 10"
    c.nos.append(vazio)
    vis(c, vazio, [(t_jogando, t1)])
    selo(c, "Nada mostra", x1 + 50, (y0 + y1) / 2, p("nada mostra", t_jogando), t1, ok=False, r=36)
    moldura(c, "Placar vazio", x0 - 10, y0 - 10, x1 + 10, y1 + 10, p("vai aparecer", t_jogando), t1, piscadas=3)
    salvar(c, "comeca-em-zero")


def a1p5():
    """Moedas A1P5: cada moeda soma um e não conta de novo, e as seis moedas num grupo (moedasDoCaminho)."""
    c, t0, t1 = cena("Um grupo de moedas", "Lembra da experiência da terceira parte", "com alguma moeda do grupo.")
    t_grupo = p("As seis moedas estão num grupo", t0)
    t_junta = p("Um grupo junta", t_grupo)
    t_encontro = p("Por isso, o encontro", t_junta)
    titulo(c, [("Cada moeda soma ", False), ("um", True)], t0 + 0.05, t_grupo - 0.05)
    titulo(c, [("Um ", False), ("grupo", True)], t_grupo, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.1, t1)
    pts, pegas = caminhada(t0 + 0.6, min(t0 + 3.4, t_grupo - 0.5), ate=2)
    t_encosta = t_encontro + 1.2
    pn.personagem(t0 + 0.1, t1, pts + [(t_grupo, 21, TRILHA_Y), (t_encontro + 0.3, 21, TRILHA_Y),
                                       (t_encosta, 60, TRILHA_Y)])
    for k in range(6):
        pn.moeda(k, t0 + 0.15, t_grupo if k < 2 else t1, t_pega=pegas[k] if k < 2 else None)
    # De volta ao começo: as duas moedas voltam; no "encontro", o personagem encosta na primeira, que é do grupo.
    pn.moeda(0, t_grupo + 0.1, t1, t_pega=t_encosta)
    pn.moeda(1, t_grupo + 0.1, t1)
    caixa_var(c, "moedas", "moedas", DIREITA, 560, [(t0 + 0.4, "0")] + [(t + 0.1, str(k + 1)) for k, t in
                                                                      enumerate(pegas)], t0 + 0.3, t_grupo - 0.05,
              w=320)
    zona_moedas(c, pn, t_grupo + 0.2, t1)
    rotulo(c, "Nome do grupo", "moedasDoCaminho", 1085, 560, t_grupo + 0.5, t1, estilo="codigo")
    rotulo(c, "Uma regra", "Uma regra para todas", DIREITA, 760, t_junta + 0.3, t1, estilo="termo", largura=380)
    moldura(c, "Uma regra", DIREITA - 206, 760 - 62, DIREITA + 206, 760 + 62, p("para todos de uma vez", t_junta),
            t_encontro, piscadas=2)
    rotulo(c, "Encontro", "Encontro com o grupo", DIREITA, 920, t_encontro + 0.2, t1, estilo="acao", largura=380)
    salvar(c, "um-grupo-de-moedas")


def a1p6():
    """Moedas A1P6: o número na tela, o de agora, o tempo todo (o placar a cada quadro do jogo)."""
    c, t0, t1 = cena("O número na tela", "Lembra da experiência da terceira parte", "enquanto estiver rodando.")
    t_agora = p("Agora a gente vai colocar", t0)
    t_placar = p("O placar precisa mostrar", t_agora)
    t_quadro = p("Por isso, ele vai no bloco", t_placar)
    titulo(c, [("O número ", False), ("muda", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("O número na ", False), ("tela", True)], t_agora, t_quadro - 0.05)
    titulo(c, [("A cada ", False), ("quadro", True)], t_quadro, t1)
    pn = Painel(c, t0 + 0.05, t1, **PEQUENO)
    pn.cenario(t0 + 0.1, t1)
    pts, pegas = caminhada(t0 + 0.6, min(t_quadro + 2.5, t1 - 0.8), ate=4)
    pn.personagem(t0 + 0.1, t1, [(t0, 21, TRILHA_Y)] + pts)
    for k in range(6):
        pn.moeda(k, t0 + 0.15, t1, t_pega=pegas[k] if k < 4 else None)
    caixa_var(c, "moedas", "moedas", DIREITA, 520, [(t0 + 0.4, "0")] + [(t + 0.1, str(k + 1)) for k, t in
                                                                      enumerate(pegas)], t0 + 0.3, t1, w=320)
    # O placar no canto do jogo aparece no "colocar esse número na tela" e acompanha a variável.
    feitas = [(t + 0.1, k + 1) for k, t in enumerate(pegas) if t + 0.1 > t_agora]
    antes = sum(1 for t in pegas if t + 0.1 <= t_agora)
    pn.placar([(t_agora + 0.2, antes)] + feitas, t_agora + 0.2, t1)
    x0, y0 = pn.ponto(6, 38)
    x1, y1 = pn.ponto(150, 80)
    moldura(c, "Placar", x0, y0, x1, y1, t_placar, t_placar + 1.4, piscadas=2)
    rotulo(c, "A cada quadro", "A cada quadro do jogo", DIREITA, 800, t_quadro + 0.2, t1, estilo="codigo",
           largura=360)
    salvar(c, "o-numero-na-tela")


def a1p7():
    """Moedas A1P7: lembra da experiência (menos de 5 fecha; com 6, pelo menos 5 abre e exatamente 5 não), chegar
    ao baú é um encontro, a condição e o bloco Se, cinco ou mais (o maior ou igual) e a pergunta da Debinha, com as
    plaquinhas de novo."""
    c, t0, t1 = cena("Lembra do baú", "Lembra da experiência da terceira parte", "como encostar numa moeda.")
    t_mais = p("E, com mais de", t0)
    t_ex = p("a pergunta exatamente", t_mais)
    t_prim = p("Primeiro, o jogo precisa perceber", t_ex)
    t_enc = p("Chegar ao baú é um encontro", t_prim)
    t_abriu = p("abriu o baú", t_mais)
    t_monta = p("Agora a gente vai montar", t_ex)
    titulo(c, [("Lembra da ", False), ("experiência?", True)], t0 + 0.05, t_monta - 0.05)
    titulo(c, [("Agora no seu ", False), ("jogo", True)], t_monta, t_prim - 0.05)
    titulo(c, [("Um ", False), ("encontro", True)], t_prim, t1)
    # Menos de 5: fechado e avisa. Com 6: pelo menos 5 abre, exatamente 5 não.
    t_menos = p("Com menos de", t0)
    t_fechado = p("o baú ficava fechado", t_menos)
    t_avisava = p("e avisava", t_fechado)
    zappy_vivo(c, "pensando", 520, 460, 300, t0 + 0.1, t_menos - 0.05)
    caixa_var(c, "menos", "moedas", 330, 470, [(t_menos + 0.2, "3")], t_menos, t_mais - 0.05, w=300)
    em_cartao(c, "Baú · menos", "bau-fechado", 800, 520, 300, t_fechado, t_mais - 0.05)
    selo(c, "Fechado", 960, 420, t_fechado + 0.3, t_mais - 0.05, ok=False)
    rotulo(c, "Avisava", "Faltam moedas", 800, 800, t_avisava, t_mais - 0.05, estilo="escuro")
    caixa_var(c, "seis", "moedas", 640, 420, [(t_mais + 0.1, "6")], t_mais, t_prim - 0.05, w=300)
    plaquinha(c, "pelo menos · lembra", "Pelo menos 5", 330, 640, t_mais + 0.3, t_prim - 0.05, w=400)
    plaquinha(c, "exatamente · lembra", "Exatamente 5", 950, 640, t_ex, t_prim - 0.05, w=400)
    em_cartao(c, "Aberto · lembra", "bau-aberto", 330, 880, 200, t_mais + 0.6, t_prim - 0.05)
    selo(c, "Abriu · lembra", 470, 840, t_abriu, t_prim - 0.05)
    em_cartao(c, "Fechado · lembra", "bau-fechado", 950, 880, 200, t_ex + 0.3, t_prim - 0.05)
    pn = Painel(c, t_prim, t1, **GRANDE)
    pn.cenario(t_prim + 0.1, t1)
    pn.bau(t_prim + 0.1, t1)
    chega = max(t_prim + 1.0, min(t_prim + 1.8, t_enc))
    pn.personagem(t_prim + 0.1, t1, [(t_prim + 0.3, 21, TRILHA_Y), (chega, 30, 222)])
    rotulo(c, "Encontro", "Encontro", 660, 600, max(t_enc, chega + 0.1), t1, estilo="acao", tam="g")
    # "como encostar numa moeda": uma moeda do caminho pisca.
    mx, my = pn.ponto(95 + 12, 166 + 12)
    pn.moeda(0, t_prim + 0.15, t1)
    moldura(c, "Como a moeda", mx - 50, my - 50, mx + 50, my + 50, p("como encostar", t_enc), t1, piscadas=3)
    salvar(c, "lembra-do-bau")

    c, t0, t1 = cena("Uma condição", "Agora o baú vai fazer uma pergunta", "uma condição no jogo")
    t1 += 1.2  # "é o bloco Se" (a transcrição ouve "é o bloco c")
    t_cond = p("se chama condição", t0)
    t_quem = p("Quem faz uma condição", t_cond)
    titulo(c, [("Sim ou ", False), ("não", True)], t0 + 0.05, t_cond - 0.05)
    titulo(c, [("Uma ", False), ("condição", True)], t_cond, t1)
    em_cartao(c, "Baú", "bau-fechado", 330, 760, 360, t0 + 0.15, t1)
    balao_fala(c, "Pergunta do baú", "Tem pelo menos 5 moedas?", (420, 600), t0 + 0.4, t1, tam=38, maxw=440)
    larg = largura_comum(c, ["Sim", "Não"], tam="g")
    rotulo(c, "Sim", "Sim", 880, 820, t0 + 1.1, t1, estilo="reacao", tam="g", largura=larg)
    rotulo(c, "Não", "Não", 1130, 820, t0 + 1.4, t1, estilo="escuro", tam="g", largura=larg)
    rotulo(c, "Bloco Se", "Se", 1000, 560, t_quem + 0.6, t1, estilo="codigo", tam="g")
    salvar(c, "uma-condicao")

    c, t0, t1 = cena("Cinco ou mais", "Agora o sinal", "tracinho embaixo.")
    t_quer = p("quer dizer", t0)
    t_sinal = p("O sinal que pergunta isso", t_quer)
    titulo(c, [("Pelo menos ", False), ("5", True)], t0 + 0.05, t_sinal - 0.05)
    titulo(c, [("Maior ou ", False), ("igual", True)], t_sinal, t1)
    for k, n in enumerate(range(3, 9)):
        t = t0 + 0.4 + 0.18 * k
        x = 170 + 200 * k
        rotulo(c, f"Número {n}", str(n), x, 500, t, t1, estilo="termo", tam="g", largura=150)
        if n >= 5:
            selo(c, f"Aceita {n}", x + 62, 432, max(t_quer, t) + 0.15 * (n - 5), t1, r=34)
    maior_ou_igual(c, 560, 790, t_sinal, t1, s=1.8)
    rotulo(c, "Cinco", "5", 820, 790, t_sinal + 0.3, t1, estilo="acao", tam="g", largura=170)
    # "que tem um tracinho embaixo": o tracinho pisca.
    moldura(c, "Tracinho", 440, 870, 680, 950, p("tracinho", t_sinal) - 0.2, t1, piscadas=3)
    salvar(c, "cinco-ou-mais")

    # 4. O Se pergunta se moedas é pelo menos 5; a pergunta da Debinha (com seis, abre?) na coluna da direita;
    # depois, as plaquinhas de novo (o roteiro pede): com seis, pelo menos 5 abre e exatamente 5 não.
    c, t0, t1 = cena("Pelo menos 5", "Pronto: agora o se pergunta", "como você viu na experiência.")
    t_ou = p("ou seja", t0)
    t_deb = p("E se eu juntar", t_ou) - 0.3
    t_abre = p("Abre, sim", t_deb)
    t_igual = p("Com o sinal de igual", t_abre)
    titulo(c, [("Pelo menos ", False), ("5", True)], t0 + 0.05, t_deb - 0.05)
    caixa_var(c, "pergunta", "moedas", 330, 600, [(t0 + 0.3, "5")], t0 + 0.2, t_deb - 0.05, w=320)
    maior_ou_igual(c, 640, 600, t0 + 0.5, t_deb - 0.05, s=1.1)
    rotulo(c, "Cinco · pergunta", "5", 840, 600, t0 + 0.7, t_deb - 0.05, estilo="acao", tam="g")
    em_cartao(c, "Baú · pergunta", "bau-aberto", 1080, 600, 240, t_ou, t_deb - 0.05)
    # Debinha: seis moedas e o baú, na coluna.
    caixa_var(c, "debinha", "moedas", COLUNA, 580, [(t_deb + 0.2, "6")], t_deb + 0.1, t_abre - 0.05, w=320)
    em_cartao(c, "Baú · Debinha", "bau-fechado", COLUNA, 850, 240, t_deb + 0.4, t_abre - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 360, t_deb + 0.7, t_abre - 0.05, estilo="escuro", tam="g")
    titulo(c, [("Com 6, ", False), ("abre", True)], t_abre, t_igual - 0.05)
    titulo(c, [("Com o igual, ", False), ("não", True)], t_igual, t1)
    caixa_var(c, "seis", "moedas", 640, 420, [(t_abre + 0.1, "6")], t_abre, t1, w=300)
    plaquinha(c, "pelo menos · de novo", "Pelo menos 5", 330, 640, t_abre + 0.2, t1, w=400)
    em_cartao(c, "Aberto · de novo", "bau-aberto", 330, 880, 200, t_abre + 0.5, t1)
    selo(c, "Abre", 470, 840, t_abre + 0.7, t1)
    # "o maior ou igual aceita 5 ou mais": a plaquinha do pelo menos pisca.
    moldura(c, "Aceita", 120, 570, 540, 690, p("aceita", t_abre), t_igual - 0.05, piscadas=2)
    plaquinha(c, "exatamente · de novo", "Exatamente 5", 950, 640, t_igual, t1, w=400)
    em_cartao(c, "Fechado · de novo", "bau-fechado", 950, 880, 200, t_igual + 0.3, t1)
    selo(c, "Não abre", 1090, 840, t_igual + 0.5, t1, ok=False)
    # "como você viu na experiência": o baú fechado pisca.
    moldura(c, "Como viu", 830, 770, 1070, 990, p("como você viu", t_igual), t1, piscadas=2)
    salvar(c, "pelo-menos-5")


def a1p8():
    """Moedas A1P8: as duas respostas do aviso (o sim e o não), o senão e o fecho (as três regras das moedas)."""
    c, t0, t1 = cena("As duas respostas", "E, quando o baú abre", "as duas respostas!")
    t_agora = p("Agora o aviso vai contar", t0)
    titulo(c, [("O aviso não ", False), ("conta", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("As duas ", False), ("respostas", True)], t_agora, t1)
    pn = Painel(c, t0 + 0.05, t_agora - 0.05, **GRANDE)
    pn.cenario(t0 + 0.1, t_agora - 0.05)
    pn.bau(t0 + 0.1, t_agora - 0.05, t_abre=t0 + 0.6)
    pn.personagem(t0 + 0.1, t_agora - 0.05, [(t0, 30, 222)])
    em_cartao(c, "Aberto", "bau-aberto", 300, 520, 240, t_agora + 0.1, t1)
    rotulo(c, "Sim", "O baú abriu!", 800, 520, t_agora + 0.3, t1, estilo="reacao", largura=520)
    em_cartao(c, "Fechado", "bau-fechado", 300, 800, 240, t_agora + 0.6, t1)
    rotulo(c, "Não", "Pede pelo menos 5", 800, 800, t_agora + 0.8, t1, estilo="escuro", largura=520)
    selo(c, "Não abriu", 1090, 760, t_agora + 1.0, t1, ok=False)
    salvar(c, "as-duas-respostas")

    c, t0, t1 = cena("O senão", "Para a resposta do não", "esse espaço agora.")
    t_so = p("Só que o", t0)
    titulo(c, [("O espaço do ", False), ("não", True)], t0 + 0.05, t1)
    em_cartao(c, "Aberto · então", "bau-aberto", 300, 500, 220, t0 + 0.2, t1)
    larg = largura_comum(c, ["então", "senão"], tam="g", estilo="codigo")
    rotulo(c, "Então", "então", 640, 500, t0 + 0.35, t1, estilo="codigo", tam="g", largura=larg)
    rotulo(c, "Resposta do sim", "O baú abriu!", 990, 500, t0 + 0.5, t1, estilo="reacao")
    em_cartao(c, "Fechado · senão", "bau-fechado", 300, 760, 220, t0 + 0.8, t1)
    rotulo(c, "Senão", "senão", 640, 760, t0 + 0.95, t1, estilo="codigo", tam="g", largura=larg)
    rotulo(c, "Resposta do não", "Pede pelo menos 5", 990, 760, t0 + 1.1, t1, estilo="escuro")
    moldura(c, "Senão", 520, 690, 760, 830, t_so + 0.3, t1, piscadas=3)
    salvar(c, "o-senao")

    c, t0, t1 = cena("Pronto", "Pronto, você programou as moedas", "decide pela quantidade!")
    t_conta = p("cada moeda conta", t0)
    t_tela = p("o número aparece", t_conta)
    t_decide = p("e o baú decide", t_tela)
    titulo(c, [("Moedas no ", False), ("caminho!", True)], t0 + 0.05, t1)
    # Os três cartões entram logo; cada regra aparece na sua palavra (antes, a cena começava vazia).
    for k, x in enumerate((140, 525, 910)):
        cartao(c, f"Regra {k + 1}", x, 400, x + 330, 860, t0 + 0.1 + 0.15 * k, t1)
    pega = min(t_conta + 0.9, t_tela - 0.4)
    m = figura_solta(c, "Moeda", "moeda", 305, 660, 170, t_conta + 0.1, pega + 0.35, pop=False)
    my = m["transform"]["y"]
    c.trilha(m, "y", [(pega, my, SUAVE), (pega + 0.35, my - 70, None)])
    rotulo(c, "Mais um", "+1", 305, 560, pega + 0.15, t1, estilo="reacao", tam="g")
    rotulo(c, "Uma vez só", "Uma vez só", 305, 780, pega + 0.3, t1, estilo="termo", tam="p")
    placar = c.rect("Placar", 560, 590, 260, 100, "#14213D", rx=28, op=0)
    c.nos.append(placar)
    c.mostra(placar, t_tela + 0.1, t1, pop=True)
    for k, (a, b, n) in enumerate(((t_tela + 0.2, t_tela + 0.7, "1"), (t_tela + 0.7, t_tela + 1.2, "2"),
                                   (t_tela + 1.2, t1, "3"))):
        no = c.texto(f"Rótulo · placar {n}", f"Moedas: {n}", 690, 655, 40, BRANCO, ancora="middle", op=0)
        c.nos.append(no)
        c.mostra(no, a, b if b != t1 else t1 - 0.12, pop=True)
    abre = min(t_decide + 1.0, t1 - 0.8)
    em_cartao(c, "Baú fechado · fecho", "bau-fechado", 1075, 640, 240, t_decide + 0.1, abre)
    em_cartao(c, "Baú aberto · fecho", "bau-aberto", 1075, 640, 240, abre, t1)
    raios(c, "Abriu", 1075, 620, 170, abre + 0.1, t1)
    salvar(c, "pronto")


# ── Aula 2 (a Ilha do Farol em 3D) ────────────────────────────────────────────────────────────────────────
# O chão de grama escura em perspectiva e os renders (moedas-render-modelos.py): o aventureiro que anda, a moeda,
# o baú que abre (os quadros da animação) e o placar do canto. As moedas da trilha, da frente para o fundo.
TRILHA3 = [(300, 975), (470, 880), (640, 795), (800, 715), (945, 645)]
COMECO3 = (200, 985)


def onde3(x, y):
    return (x, y, esc(y))


def chao3d(c, t0, t1):
    """O chão de grama escura, como na Ilha e no Jardim: no dourado do fundo, a areia sumia."""
    return chao(c, t0, t1, cor="#3E8E5A", borda="#2F7347")


def arte(c, arq, x, y, largura, t0, t1):
    """Uma imagem inteira (o jogo pronto) num cartão branco."""
    _, w, _ = c.imagem(arq)
    g, _ = c.bloco(arq, x, y, largura / w, fundo=BRANCO, pad=12)
    c.mostra(g, t0, t1, pop=True)
    return g


def tres_regras_3d(c, t0, t1, t_a, t_b, t_c):
    """As três regras das moedas em três cartões: a moeda soma 1 uma vez só, o número na tela, o baú abre."""
    for k, x in enumerate((140, 525, 910)):
        cartao(c, f"Regra {k + 1}", x, 400, x + 330, 860, t0 + 0.1 + 0.15 * k, t1)
    pega = min(t_a + 0.9, t_b - 0.4)
    moeda(c, "Moeda", 305, 760, t_a + 0.1, t_pega=pega, s=0.6)
    rotulo(c, "Mais um", "+1", 305, 520, pega + 0.15, t1, estilo="reacao", tam="g")
    rotulo(c, "Uma vez só", "Uma vez só", 305, 800, pega + 0.3, t1, estilo="termo", tam="p")
    placar(c, 575, 575, [(t_b + 0.1, "0"), (t_b + 0.6, "1"), (t_b + 1.1, "2")], t_b + 0.1, t1)
    bau(c, 1075, 800, t_c + 0.1, t1, t_abre=min(t_c + 1.0, t1 - 0.8), s=0.4)


def a2p1():
    """Moedas A2P1: o título Moedas na ilha sobre o jogo (o roteiro pede; do 2D para o 3D), a mesma regra, a
    pergunta do Dedé e a tecla R."""
    c, t0, t1 = cena("Moedas na ilha", "Na Aula 1", "em três dimensões!")
    t_agora = p("Agora as moedas chegaram", t0)
    t_tres = p("em três dimensões", t_agora)
    titulo(c, [("Moedas na ", False), ("ilha", True)], t0 + 0.05, t1)
    pn = Painel(c, t0 + 0.05, t_agora - 0.05, **GRANDE)
    pn.cenario(t0 + 0.1, t_agora - 0.05)
    pn.personagem(t0 + 0.15, t_agora - 0.05, [(t0, 21, TRILHA_Y)])
    for k in range(6):
        pn.moeda(k, t0 + 0.2 + 0.06 * k, t_agora - 0.05)
    pn.bau(t0 + 0.2, t_agora - 0.05)
    rotulo(c, "2D", "2D", 650, 950, t0 + 0.6, t_agora - 0.05, estilo="acao", tam="g")
    arte(c, "jogo-moedas-3d", 150, 330, 1000, t_agora, t1)
    seta(c, "Profundidade", (420, 860), (700, 560), t_agora + 0.4, t1)
    rotulo(c, "3D", "3D", 1000, 860, t_tres, t1, estilo="acao", tam="g")
    salvar(c, "moedas-na-ilha")

    c, t0, t1 = cena("A mesma regra", "A regra continua a mesma", "pelo menos 5 moedas.")
    titulo(c, [("A mesma ", False), ("regra", True)], t0 + 0.05, t1)
    tres_regras_3d(c, t0, t1, p("cada moeda soma um", t0), p("o número aparece na tela", t0), p("e o baú abre", t0))
    salvar(c, "a-mesma-regra")

    # A pergunta do Dedé (o baú está no mesmo lugar do 2D?), na coluna da direita e sem título; depois, isso a
    # criança descobre jogando.
    c, t0, t1 = cena("Mesmo lugar?", "o baú está no mesmo lugar", "para você descobrir.", recua=0.7)
    t_deixo = p("Isso eu deixo", t0)
    em_cartao(c, "Baú 2D · Dedé", "bau-fechado", 1000, 470, 200, t0 + 0.1, t_deixo - 0.05)
    seta(c, "Para o 3D", (1060, 600), (1110, 660), t0 + 0.5, t_deixo - 0.05)
    em_cartao(c, "Baú 3D · Dedé", "bau-3d-fechado", 1150, 820, 240, t0 + 0.8, t_deixo - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 380, t0 + 1.1, t_deixo - 0.05, estilo="escuro", tam="g")
    t0 = t_deixo
    titulo(c, [("Descubra ", False), ("jogando", True)], t0 + 0.05, t1)
    zappy_vivo(c, "pensando", 160, 400, 380, t0 + 0.1, t1)
    em_cartao(c, "Baú · descubra", "bau-3d-fechado", 820, 680, 440, t0 + 0.15, t1)
    rotulo(c, "Dúvida · descubra", "?", 1060, 430, t0 + 0.3, t1, estilo="escuro", tam="g")
    salvar(c, "mesmo-lugar")

    c, t0, t1 = cena("Outra partida", "Para começar outra partida", "toque na tecla R.")
    t_r = p("tecla R", t0)
    titulo(c, [("Outra ", False), ("partida", True)], t0 + 0.05, t1)
    chao3d(c, t0 + 0.05, t1)
    for k, (x, y) in enumerate(TRILHA3[1:], start=1):
        moeda(c, f"Moeda {k + 1}", x, y, t0 + 0.15 + 0.06 * k, t1=t1)
    moeda(c, "Moeda 1 · de volta", *TRILHA3[0], t_r + 0.4, t1=t1)
    personagem(c, "Aventureiro", t0 + 0.2, t1, [(t0, onde3(390, 940)), (t_r + 0.15, t_r + 0.9, onde3(390, 940),
                                                                        onde3(*COMECO3))])
    r = tecla(c, "Tecla R", 1200, 560, rotulo="R", s=1.5, cor="#7A4A16")
    c.mostra(r, t0 + 0.3, t1)
    aperta(c, r, [t_r + 0.05], s=1.5)
    moldura(c, "Tecla R", 1200 - 84, 560 - 80, 1200 + 84, 560 + 80, t_r - 0.05, t1, piscadas=1)
    salvar(c, "outra-partida")


def a2p2():
    """Moedas A2P2: o cofrinho nasce em Ao iniciar, o grupo das moedas da ilha (com a pergunta do Dedé, onde fica o
    encontro: em Quando acontecer) e o nome moeda."""
    c, t0, t1 = cena("O cofrinho", "Primeiro, o cofrinho", "na área Ao iniciar.")
    t_com = p("desde o começo da partida", t0)
    t_area = p("Por isso, ela vai", t_com)
    titulo(c, [("O ", False), ("cofrinho", True)], t0 + 0.05, t_area - 0.05)
    titulo(c, [("Ao ", False), ("iniciar", True)], t_area, t1)
    porquinho(c, 400, 720, 1.0, t0 + 0.1, t1)
    n = c.texto("Rótulo · cofrinho 0", "0", 375, 765, 110, TINTA, ancora="middle", op=0)
    c.nos.append(n)
    c.mostra(n, t0 + 0.4, t1 - 0.12, pop=True)
    caixa_var(c, "moedas", "moedas", 980, 560, [(t0 + 0.8, "0")], t0 + 0.6, t1, w=380)
    # "a variável moedas precisa existir": a caixa pisca.
    moldura(c, "Variável", 980 - 206, 560 - 150, 980 + 206, 560 + 92, p("a variável moedas", t0), t_com, piscadas=2)
    rotulo(c, "Começo", "Começo da partida", 980, 760, t_com, t1, estilo="reacao", largura=400)
    rotulo(c, "Ao iniciar", "Ao iniciar", 980, 900, t_area + 0.1, t1, estilo="codigo")
    salvar(c, "o-cofrinho")

    # O grupo das moedas; a pergunta do Dedé (onde fica esse encontro?) na coluna da direita; depois, em Quando
    # acontecer, como no 2D. Acaba antes do "Encontre essa área" (gesto na tela).
    c, t0, t1 = cena("O grupo", "Agora o encontro com as moedas", "como no jogo 2D.")
    t_grupo = p("As moedas da ilha", t0)  # a transcrição ouve "em um grupo"
    t_deb = p("E onde fica esse encontro", t_grupo) - 0.3
    t_area = p("Na área Quando acontecer", t_deb)
    titulo(c, [("Um ", False), ("grupo", True)], t0 + 0.05, t_deb - 0.05)
    chao3d(c, t0 + 0.05, t_deb - 0.05)
    for k, (x, y) in enumerate(TRILHA3):
        moeda(c, f"Moeda {k + 1}", x, y, t0 + 0.2 + 0.1 * k, t1=t_deb - 0.05)
    grupo = c.rect("Grupo", 220, 560, 820, 450, "none", rx=60, stroke="#FFC83D", sw=8, op=0)
    grupo["attrs"]["stroke-dasharray"] = "26 18"
    c.nos.append(grupo)
    vis(c, grupo, [(t_grupo, t_deb - 0.05)])
    rotulo(c, "Nome do grupo", "moedasDoCaminho", 640, 480, t_grupo + 0.2, t_deb - 0.05, estilo="codigo")
    figura_solta(c, "Aventureiro · Dedé", "aventureiro-parado", 1000, 500, 260, t_deb + 0.1, t_area - 0.05)
    seta(c, "Até a moeda", (1060, 690), (1110, 740), t_deb + 0.4, t_area - 0.05)
    figura_solta(c, "Moeda · Dedé", "moeda-3d", 1160, 840, 220, t_deb + 0.6, t_area - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 380, t_deb + 0.9, t_area - 0.05, estilo="escuro", tam="g")
    t0 = t_area
    titulo(c, [("Quando ", False), ("acontecer", True)], t0 + 0.05, t1)
    chao3d(c, t0 + 0.05, t1)
    for k, (x, y) in enumerate(TRILHA3):
        moeda(c, f"Moeda {k + 1} · encontro", x, y, t0 + 0.1, t_pega=(t0 + 1.2 if k == 0 else None), t1=t1)
    personagem(c, "Aventureiro · encontro", t0 + 0.1, t1, [(t0 + 0.2, t0 + 1.2, onde3(*COMECO3), onde3(250, 990))])
    rotulo(c, "Quando acontecer", "Quando acontecer", 700, 480, t0 + 0.4, t1, estilo="codigo", tam="g")
    salvar(c, "o-grupo")

    c, t0, t1 = cena("O nome moeda", "É por esse nome", "acabou de encostar.")
    titulo(c, [("O nome ", False), ("moeda", True)], t0 + 0.05, t1)
    chao3d(c, t0 + 0.05, t1)
    for k, (x, y) in enumerate(TRILHA3[:3]):
        moeda(c, f"Moeda {k + 1}", x, y, t0 + 0.1, t1=t1)
    personagem(c, "Aventureiro", t0 + 0.1, t1, [(t0 + 0.3, t0 + 1.3, onde3(*COMECO3), onde3(250, 990))])
    moldura(c, "Encostou", 300 - 90, 975 - 190, 300 + 90, 975 - 10, t0 + 1.35, t1, piscadas=2)
    rotulo(c, "Nome", "moeda", 330, 700, t0 + 1.5, t1, estilo="codigo", tam="g")
    salvar(c, "o-nome-moeda")


def a2p3():
    """Moedas A2P3: a cada quadro da cena (como a cada quadro do jogo, na Aula 1) e a pergunta do Dedé (por que não
    sobe na volta), com as moedas que já saíram da cena."""
    c, t0, t1 = cena("A cada quadro", "Na Aula 1, o placar ficava", "o valor de agora.")
    t_ilha = p("Na ilha é igual", t0)
    t_agora = p("para mostrar sempre", t_ilha)
    titulo(c, [("A cada quadro do ", False), ("jogo", True)], t0 + 0.05, t_ilha - 0.05)
    titulo(c, [("A cada quadro da ", False), ("cena", True)], t_ilha, t1)
    pn = Painel(c, t0 + 0.05, t_ilha - 0.05, **PEQUENO)
    pn.cenario(t0 + 0.1, t_ilha - 0.05)
    pn.personagem(t0 + 0.1, t_ilha - 0.05, [(t0, 115, TRILHA_Y)])
    for k in range(2, 6):
        pn.moeda(k, t0 + 0.15, t_ilha - 0.05)
    pn.placar([(t0 + 0.3, 2)], t0 + 0.3, t_ilha - 0.05)
    rotulo(c, "A cada quadro do jogo", "A cada quadro do jogo", DIREITA, 640, t0 + 0.5, t_ilha - 0.05,
           estilo="codigo", largura=360)
    passo = max(0.5, min(0.9, (t_agora - t_ilha) / 4))
    for k in range(4):
        t = t_ilha + 0.2 + passo * k
        x = 140 + 280 * k
        cartao(c, f"Quadro {k + 1}", x, 420, x + 240, 640, t, t1)
        placar(c, x + 20, 475, [(t + 0.1, str(k))], t + 0.1, t1, tam=0.87)
    rotulo(c, "A cada quadro da cena", "A cada quadro da cena", 640, 820, t_ilha + 0.4, t1, estilo="codigo",
           tam="g")
    # "para mostrar sempre o valor de agora": os quatro quadros piscam juntos.
    moldura(c, "Sempre", 124, 404, 1236, 656, t_agora, t1, piscadas=3)
    salvar(c, "a-cada-quadro")

    c, t0, t1 = cena("Já saíram", "Por que o número não sobe", "em moeda nenhuma.", recua=0.3)
    t_porque = p("Porque as moedas", t0)
    placar(c, 1000, 430, [(t0 + 0.2, "5")], t0 + 0.1, t_porque - 0.05)
    figura_solta(c, "Aventureiro · Dedé", "aventureiro-parado", 1100, 760, 260, t0 + 0.3, t_porque - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 340, t0 + 0.7, t_porque - 0.05, estilo="escuro", tam="g")
    t0 = t_porque
    titulo(c, [("Já ", False), ("saíram", True)], t0 + 0.05, t1)
    chao3d(c, t0 + 0.05, t1)
    for k, (x, y) in enumerate(TRILHA3):
        vaga(c, f"Vaga {k + 1}", x, y, t0 + 0.15 + 0.08 * k, t1)
    placar(c, 150, 320, [(t0 + 0.2, "5")], t0 + 0.2, t1)
    personagem(c, "Aventureiro", t0 + 0.1, t1, [(t0 + 0.4, max(t0 + 2.4, t1 - 0.5), onde3(940, 660),
                                                 onde3(250, 990))])
    salvar(c, "ja-sairam")


def a2p4():
    """Moedas A2P4: a mesma pergunta do baú (do 2D para o 3D), chegar ao baú é um encontro, pelo menos 5 (4 não abre,
    5 e 6 abrem) e a pergunta do Dedé (quem abre o baú: a animação abrir)."""
    c, t0, t1 = cena("A pergunta do baú", "Na Aula 1, o baú do jogo 2D", "como encostar numa moeda.")
    t_ilha = p("Na ilha, a pergunta é a mesma", t0)
    t_monta = p("Agora a gente vai montar", t_ilha)
    t_prim = p("Primeiro, o jogo precisa perceber", t_monta)
    t_enc = p("Chegar ao baú é um encontro", t_prim)
    titulo(c, [("A pergunta do ", False), ("baú", True)], t0 + 0.05, t_prim - 0.05)
    titulo(c, [("Um ", False), ("encontro", True)], t_prim, t1)
    em_cartao(c, "Baú 2D", "bau-fechado", 330, 720, 280, t0 + 0.15, t_prim - 0.05)
    # "perguntava se moedas é pelo menos cinco": as moedas aparecem ao lado do baú, uma por uma.
    t_perg = p("perguntava", t0)
    for k in range(5):
        figura_solta(c, f"Moeda 2D {k + 1}", "moeda", 540 + 70 * (k % 3), 900 - 70 * (k // 3), 80,
                     t_perg + 0.2 * k, t_prim - 0.05)
    balao_fala(c, "Pergunta do baú", "Tem pelo menos 5 moedas?", (420, 560), t0 + 0.5, t_prim - 0.05, tam=38,
               maxw=440)
    seta(c, "Para a ilha", (530, 760), (680, 760), t_ilha, t_prim - 0.05)
    em_cartao(c, "Baú 3D", "bau-3d-fechado", 920, 740, 340, t_ilha + 0.2, t_prim - 0.05)
    selo(c, "A mesma", 1080, 580, t_ilha + 0.6, t_prim - 0.05)
    moldura(c, "Baú da ilha", 920 - 190, 740 - 190, 920 + 190, 740 + 190, t_monta, t_prim - 0.05, piscadas=2)
    chao3d(c, t_prim, t1)
    bau(c, 330, 830, t_prim + 0.1, t1, s=0.4)
    chega = max(t_prim + 1.0, min(t_prim + 1.8, t_enc))
    personagem(c, "Aventureiro", t_prim + 0.1, t1, [(t_prim + 0.3, chega, onde3(1000, 990), onde3(560, 880))])
    rotulo(c, "Encontro", "Encontro", 660, 560, max(t_enc, chega + 0.1), t1, estilo="acao", tam="g")
    mx, my = TRILHA3[2]
    moeda(c, "Moeda · como", mx, my, t_prim + 0.2, t1=t1)
    moldura(c, "Como a moeda", mx - 70, my - 150, mx + 70, my - 10, p("como encostar", t_enc), t1, piscadas=3)
    salvar(c, "a-pergunta-do-bau")

    c, t0, t1 = cena("Pelo menos 5", "Pronto: agora o se pergunta", "o baú abre.")
    t_ou = p("ou seja", t0)
    t_sim = p("Agora a resposta do sim", t_ou)
    titulo(c, [("Pelo menos ", False), ("5", True)], t0 + 0.05, t_sim - 0.05)
    titulo(c, [("O baú ", False), ("abre", True)], t_sim, t1)
    cartao(c, "Linhas", 140, 330, 1220, 1000, t0 + 0.1, t1)
    for k, (num, abre) in enumerate((("4", False), ("5", True), ("6", True))):
        y, t = 350 + 215 * k, t0 + 0.4 + 0.45 * k
        placar(c, 220, y + 10, [(t, num)], t, t1)
        bau(c, 690, y + 190, t, t1, t_abre=(min(t_sim + 0.3, t1 - 0.8) if abre else None), s=0.26, brilho=False)
        selo(c, f"Resposta {num}", 1060, y + 65, max(t_ou, t + 0.3), t1, ok=abre)
    salvar(c, "pelo-menos-5")

    # A pergunta do Dedé (quem abre o baú de verdade?) na coluna da direita; depois, a animação abrir, que já vem no
    # modelo do baú: você só escolhe quando ela toca.
    c, t0, t1 = cena("A animação abrir", "quem faz o baú abrir", "quando ela toca.", recua=0.5)
    t_anim = p("A animação abrir", t0)
    t_voce = p("Você só escolhe", t_anim)
    em_cartao(c, "Baú · Dedé", "bau-3d-fechado", 1100, 640, 320, t0 + 0.1, t_anim - 0.05)
    rotulo(c, "Dúvida", "?", 1195, 380, t0 + 0.5, t_anim - 0.05, estilo="escuro", tam="g")
    t0 = t_anim
    titulo(c, [("A animação ", False), ("abrir", True)], t0 + 0.05, t_voce - 0.05)
    titulo(c, [("Você escolhe ", False), ("quando", True)], t_voce, t1)
    cartao(c, "Baú que abre", 140, 340, 700, 1000, t0 + 0.05, t1)
    bau(c, 420, 920, t0 + 0.15, t1, t_abre=max(t0 + 0.8, min(t0 + 1.2, t1 - 0.8)), s=0.6)
    rotulo(c, "Abrir", "abrir", 960, 560, t0 + 0.3, t1, estilo="codigo", tam="g")
    rotulo(c, "Quando", "Você escolhe quando", 960, 780, t_voce + 0.1, t1, estilo="termo", largura=400)
    salvar(c, "a-animacao-abrir")


def a2p5():
    """Moedas A2P5: as duas respostas do aviso, o senão e o fecho (as três regras das moedas na ilha)."""
    c, t0, t1 = cena("As duas respostas", "E, quando o baú abre", "as duas respostas!")
    t_agora = p("Agora o aviso vai contar", t0)
    titulo(c, [("O aviso não ", False), ("conta", True)], t0 + 0.05, t_agora - 0.05)
    titulo(c, [("As duas ", False), ("respostas", True)], t_agora, t1)
    chao3d(c, t0 + 0.05, t_agora - 0.05)
    bau(c, 600, 880, t0 + 0.1, t_agora - 0.05, t_abre=t0 + 0.6, s=0.44)
    aviso(c, [(t0 + 0.2, "Junte moedas para o baú. Leve a chave ao Farol.")], t_agora - 0.05, y=340)
    em_cartao(c, "Aberto", "bau-3d-aberto", 300, 520, 220, t_agora + 0.1, t1)
    rotulo(c, "Sim", "O baú abriu!", 800, 520, t_agora + 0.3, t1, estilo="reacao", largura=520)
    em_cartao(c, "Fechado", "bau-3d-fechado", 300, 800, 220, t_agora + 0.6, t1)
    rotulo(c, "Não", "Pede pelo menos 5", 800, 800, t_agora + 0.8, t1, estilo="escuro", largura=520)
    selo(c, "Não abriu", 1090, 760, t_agora + 1.0, t1, ok=False)
    salvar(c, "as-duas-respostas")

    c, t0, t1 = cena("O senão", "Para a resposta do não", "esse espaço agora.")
    t_so = p("Só que o", t0)
    titulo(c, [("O espaço do ", False), ("não", True)], t0 + 0.05, t1)
    em_cartao(c, "Aberto · então", "bau-3d-aberto", 300, 500, 220, t0 + 0.2, t1)
    larg = largura_comum(c, ["então", "senão"], tam="g", estilo="codigo")
    rotulo(c, "Então", "então", 640, 500, t0 + 0.35, t1, estilo="codigo", tam="g", largura=larg)
    rotulo(c, "Resposta do sim", "O baú abriu!", 990, 500, t0 + 0.5, t1, estilo="reacao")
    em_cartao(c, "Fechado · senão", "bau-3d-fechado", 300, 760, 220, t0 + 0.8, t1)
    rotulo(c, "Senão", "senão", 640, 760, t0 + 0.95, t1, estilo="codigo", tam="g", largura=larg)
    rotulo(c, "Resposta do não", "Pede pelo menos 5", 990, 760, t0 + 1.1, t1, estilo="escuro")
    moldura(c, "Senão", 520, 690, 760, 830, t_so + 0.3, t1, piscadas=3)
    salvar(c, "o-senao")

    c, t0, t1 = cena("Pronto", "Pronto, você levou as moedas para a ilha", "pelo menos cinco!")
    titulo(c, [("Moedas na ", False), ("ilha!", True)], t0 + 0.05, t1)
    tres_regras_3d(c, t0, t1, p("cada moeda conta", t0), p("o número aparece", t0), p("e o baú abre", t0))
    salvar(c, "pronto")


PARTES = {(1, 1): a1p1, (1, 2): a1p2, (1, 3): a1p3, (1, 4): a1p4, (1, 5): a1p5, (1, 6): a1p6, (1, 7): a1p7,
          (1, 8): a1p8, (2, 1): a2p1, (2, 2): a2p2, (2, 3): a2p3, (2, 4): a2p4, (2, 5): a2p5}
PARTES[(AULA, PARTE)]()
