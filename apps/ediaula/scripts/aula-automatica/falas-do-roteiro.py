"""Escreve o "Parte N - Falas.txt" de cada parte de uma aula a partir do "Parte N - Roteiro.md" da própria pasta, quando
as vozes originais do ElevenLabs já não estão mais na pasta do curso e o preparar-pastas.py não pode rodar (A Chave do
Farol, 28/11/2026: as pastas foram montadas antes do Falas.txt existir). O Roteiro.md da pasta é o da época em que a
voz foi gerada, então as falas batem com o áudio. Mesmo formato do preparar-pastas.py (o personagem.py lê dali).

Uso: falas-do-roteiro.py <curso> <aula> [--conferir]
"""
import glob
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
CURSO, AULA = sys.argv[1], int(sys.argv[2])
CONFERIR = "--conferir" in sys.argv
cfg = json.load(open(os.path.join(AQUI, "config.json"), encoding="utf8"))
c = cfg["cursos"][CURSO]
material = os.path.expanduser(c["material"])
nome_curso = c["nome"]


def limpa(paragrafo):
    """A fala sem as direções de voz ([curious], [long pause])."""
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]+\]", "", paragrafo)).strip()


for pasta in sorted(glob.glob(os.path.join(material, f"Aula {AULA}", "Parte *"))):
    m = re.match(r"Parte (\d+) - (.+)", os.path.basename(pasta))
    if not m:
        continue
    n, titulo = int(m.group(1)), m.group(2)
    rot = os.path.join(pasta, f"Parte {n} - Roteiro.md")
    if not os.path.exists(rot):
        continue
    corpo = open(rot, encoding="utf8").read().replace("\r\n", "\n")
    f = re.search(r"\*\*Fala para ElevenLabs:\*\*\s*\n```text\n(.*?)\n```", corpo, re.S)
    if not f:
        print(f"Parte {n}: sem fala (não tem vídeo)")
        continue
    pers = [(ln.split("|")[2].strip(), ln.split("|")[5].strip())
            for ln in corpo.splitlines() if re.match(r"\| video-\S+-K\d+ \| [^|]+\|", ln)]
    nomes = sorted({nome for nome, _ in pers})
    if len(nomes) > 1:
        sys.exit(f"Parte {n}: mais de um personagem ({nomes})")
    PERS = nomes[0] if nomes else None
    kids = {limpa(fl) for _, fl in pers}
    linhas = []
    for par in f.group(1).split("\n\n"):
        lp = limpa(par)
        if lp:
            quem = f"{PERS} (só na edição kids; no adulto, a professora)" if lp in kids else "Professora"
            linhas.append(f"{quem}: {lp}")
    marcadas = sum(ln.startswith(f"{PERS} (") for ln in linhas) if PERS else 0
    if len(kids) != marcadas:
        sys.exit(f"Parte {n}: a fala de {PERS} da tabela não é um parágrafo inteiro da fala do roteiro.")
    cabeca = f"{nome_curso} · Aula {AULA} · Parte {n}. {titulo}\n\nFalas da parte, na ordem em que estão no áudio."
    if kids:
        cabeca += (f" A professora grava todas; na edição kids, a voz e o vídeo de {PERS} entram no lugar das frases "
                   "marcadas, com a professora calada nesse trecho.")
    destino = os.path.join(pasta, f"Parte {n} - Falas.txt")
    print(f"Parte {n}: {len(linhas)} falas" + (f", {marcadas} de {PERS}" if marcadas else "")
          + ("" if CONFERIR else f" -> {os.path.basename(destino)}"))
    if not CONFERIR:
        open(destino, "w", encoding="utf8", newline="\n").write(cabeca + "\n\n" + "\n\n".join(linhas) + "\n")
