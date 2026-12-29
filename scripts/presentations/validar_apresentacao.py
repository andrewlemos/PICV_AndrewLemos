from pathlib import Path
from pptx import Presentation
import argparse
import hashlib
import json
import zipfile

parser = argparse.ArgumentParser()
parser.add_argument("arquivo")
args = parser.parse_args()

arquivo = Path(args.arquivo)

prs = Presentation(str(arquivo))

problemas = []

total = 0
graficos = 0
tabelas = 0
imagens = 0
notas = 0

for numero, slide in enumerate(prs.slides, 1):

    if slide.has_notes_slide:

        if slide.notes_slide.notes_text_frame.text.strip():
            notas += 1

    for forma in slide.shapes:

        total += 1

        graficos += int(forma.has_chart)
        tabelas += int(forma.has_table)
        imagens += int(str(forma.shape_type).startswith("PICTURE"))

        tolerancia = 1000

        if (
            forma.left < -tolerancia
            or forma.top < -tolerancia
            or forma.left + forma.width > prs.slide_width + tolerancia
            or forma.top + forma.height > prs.slide_height + tolerancia
        ):

            problemas.append({
                "slide": numero,
                "forma": forma.name,
                "problema": "Elemento fora dos limites"
            })

with zipfile.ZipFile(arquivo) as pacote:

    zip_integro = pacote.testzip() is None

resumo = {
    "arquivo": arquivo.name,
    "sha256": hashlib.sha256(
        arquivo.read_bytes()
    ).hexdigest().upper(),
    "slides": len(prs.slides),
    "elementos": total,
    "graficos": graficos,
    "tabelas": tabelas,
    "imagens": imagens,
    "slides_com_notas": notas,
    "zip_integro": zip_integro,
    "problemas_geometricos": problemas,
    "validacao_estrutural_aprovada": (
        zip_integro
        and not problemas
        and notas == len(prs.slides)
        and abs(prs.slide_width / prs.slide_height - 16/9) < 0.001
    ),
    "inspecao_visual_concluida": False,
    "validacao_cientifica_concluida": False
}

destino = arquivo.with_suffix(".validacao.json")

destino.write_text(
    json.dumps(resumo, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print(json.dumps(resumo, indent=4, ensure_ascii=False))

if not resumo["validacao_estrutural_aprovada"]:
    raise SystemExit(1)
