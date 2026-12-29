import argparse
import json
from pathlib import Path

from motor_apresentacoes import gerar, BASE

parser = argparse.ArgumentParser()

parser.add_argument("especificacao")
parser.add_argument("destino")

args = parser.parse_args()

dados = json.loads(
    Path(args.especificacao).read_text(encoding="utf-8-sig")
)

catalogo = json.loads(
    (BASE / "catalogo_layouts.json").read_text(encoding="utf-8-sig")
)

layouts = {
    item["id"]: item
    for item in catalogo["layouts"]
}

for slide in dados["slides"]:

    for campo in [
        "id", "layout", "secao", "titulo",
        "mensagem_central", "notas_apresentador",
        "fontes", "conteudo"
    ]:

        if campo not in slide:
            raise ValueError(f"Campo ausente: {campo}")

    if slide["layout"] not in layouts:
        raise ValueError("Layout invalido.")

    for campo in layouts[slide["layout"]]["campos_especificos"]:

        if campo in ("titulo", "subtitulo"):
            continue

        if campo not in slide["conteudo"]:
            raise ValueError(
                f"Campo ausente no layout: {campo}"
            )

destino = gerar(dados, args.destino)

print("Apresentacao gerada:", destino)
