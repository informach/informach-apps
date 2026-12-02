"""O personagem 3D em todas as direções do jogo, para as cenas (REGRAS.md, seção 11, Helena, 02/12/2026).

    <blender-venv>/python personagem-direcoes.py <pasta dos glb> <pasta de saída> [nome] [prefixo]

Fotografa o modelo `<nome>.glb` (padrão: aventureiro) nas oito direções em que o jogo 3D o gira quando ele anda
(o runtime game-3d vira o modelo para o rumo; com duas setas, na diagonal): parado e quatro quadros do clipe
"andando" em cada uma. Mesma luz, câmera (de frente, 22 graus do alto, ortográfica) e escala dos renders das
aulas (ilha_render.py e jardim-render-modelos.py), 600 x 800: a direção "frente" sai igual ao aventureiro-parado e
aos aventureiro-andando-1 a 4 que as cenas já usam, e os pés ficam no mesmo pixel em todas as direções, para uma
figura trocar pela outra no mesmo lugar.

As direções são as da tela da cena: "direita" é andar para a direita da tela, "costas" é andar para o fundo (a
seta de cima no jogo), "frente" é vir para a frente. Saída, uma pasta por direção:

    <saída>/<direção>/<prefixo>-<direção>-parado.png
    <saída>/<direção>/<prefixo>-<direção>-andando-1.png ... -andando-4.png

As figuras ficam guardadas por personagem e servem para os próximos cursos com o mesmo personagem.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
from ilha_render import SAIDA, caixa, clipe, importar, limpar, luz_e_camera, render  # noqa: E402

args = [a for a in sys.argv[1:] if not a.endswith(".py")]
# Os dois primeiros argumentos depois do script são as pastas (ilha_render lê os dois últimos de sys.argv, então
# nome e prefixo, quando vêm, vão antes delas na linha de comando: ... personagem-direcoes.py nome prefixo glb saida).
extras = args[:-2]
NOME = extras[0] if len(extras) > 0 else "aventureiro"
PREFIXO = extras[1] if len(extras) > 1 else NOME

# O giro em torno do eixo vertical, a partir do modelo de frente para a câmera (olhando para -Y): +90 graus olha
# para +X, a direita da tela.
DIRECOES = {
    "frente": 0,
    "frente-direita": 45,
    "direita": 90,
    "costas-direita": 135,
    "costas": 180,
    "costas-esquerda": -135,
    "esquerda": -90,
    "frente-esquerda": -45,
}

limpar()
objs = importar(NOME)
faixa = clipe(objs, "andando")
# A câmera e a escala saem do modelo de frente, como nos renders das aulas (jardim-render-modelos.py), e ficam as
# mesmas em todas as direções.
lo, hi = caixa(objs)
luz_e_camera(lo, hi, 600, 800)

# Um pivô no chão, na origem do modelo (os pés): girar o pivô gira o personagem sem tirar os pés do lugar.
pivo = bpy.data.objects.new("pivo", None)
bpy.context.scene.collection.objects.link(pivo)
for o in objs:
    if o.parent is None:
        o.parent = pivo
        o.matrix_parent_inverse = pivo.matrix_world.inverted()



def foto(nome, quadro):
    """Troca de clipe com o mesmo número de quadro não reavalia a pose: passa por outro quadro antes."""
    sc = bpy.context.scene
    sc.frame_set(quadro + 1)
    sc.frame_set(quadro)
    render(nome, quadro)


base = SAIDA
for direcao, graus in DIRECOES.items():
    pivo.rotation_euler = (0, 0, math.radians(graus))
    bpy.context.view_layer.update()
    pasta = os.path.join(base, direcao)
    os.makedirs(pasta, exist_ok=True)
    # ilha_render.render grava em SAIDA: o nome leva a subpasta. O passo antes do parado, na ordem do
    # jardim-render-modelos.py: com o parado primeiro, a pose do clipe não troca e ele sai no passo.
    if faixa:
        clipe(objs, "andando")
        a, b = faixa
        for k in range(4):
            foto(os.path.join(direcao, f"{PREFIXO}-{direcao}-andando-{k + 1}"), a + round((b - a) * k / 4))
    clipe(objs, "parado")
    foto(os.path.join(direcao, f"{PREFIXO}-{direcao}-parado"), 1)
print("direções:", ", ".join(DIRECOES), "| andando:", bool(faixa))
