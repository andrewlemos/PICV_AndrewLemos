from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]

BASE = ROOT / "templates" / "presentations"

REFERENCIA = BASE / "Referencia_Visual_Fase_02.pptx"

DESTINO = BASE / "audit"

SHA_ESPERADO = (
    "0094B5923FFC175B7F4D80B88440D91F4"
    "D4598F9F50D0B91AF5A800885BBF624"
)

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def cor_rgb(cor):
    try:
        return "#" + str(cor.rgb)
    except (AttributeError, ValueError, TypeError):
        return None

hash_antes = sha256(REFERENCIA)

if hash_antes != SHA_ESPERADO:
    raise RuntimeError("Referencia divergente.")

prs = Presentation(str(REFERENCIA))

fontes = Counter()
tamanhos = Counter()
cores = Counter()
fundos = Counter()
registros = []

for numero, slide in enumerate(prs.slides, 1):

    try:
        fundo = cor_rgb(slide.background.fill.fore_color)
    except (AttributeError, ValueError, TypeError):
        fundo = None

    if fundo:
        fundos[fundo] += 1

    for forma in slide.shapes:

        if not forma.has_text_frame:
            continue

        for paragrafo in forma.text_frame.paragraphs:

            if not paragrafo.text.strip():
                continue

            fonte = paragrafo.font

            nome = fonte.name

            tamanho = (
                fonte.size.pt
                if fonte.size is not None
                else None
            )

            cor = cor_rgb(fonte.color)

            if nome:
                fontes[nome] += 1

            if tamanho is not None:
                tamanhos[tamanho] += 1

            if cor:
                cores[cor] += 1

            registros.append({
                "slide": numero,
                "forma": forma.name,
                "texto": paragrafo.text,
                "fonte_paragrafo": nome,
                "tamanho_pt": tamanho,
                "cor_rgb": cor,
                "negrito": fonte.bold,
                "italico": fonte.italic,
                "alinhamento": str(paragrafo.alignment),
                "x_pol": round(forma.left / 914400, 4),
                "y_pol": round(forma.top / 914400, 4),
                "largura_pol": round(forma.width / 914400, 4),
                "altura_pol": round(forma.height / 914400, 4)
            })

hash_depois = sha256(REFERENCIA)

if hash_antes != hash_depois:
    raise RuntimeError("Integridade nao preservada.")

resumo = {
    "auditoria_id": "AUD-VIS-PICV-002",
    "sha256_referencia": hash_antes,
    "integridade_preservada": True,
    "slides": len(prs.slides),
    "paragrafos_analisados": len(registros),
    "fontes_paragrafos": dict(fontes.most_common()),
    "tamanhos_pt": dict(tamanhos.most_common()),
    "cores_texto": dict(cores.most_common()),
    "cores_fundo": dict(fundos.most_common()),
    "escopo": "Paragrafos nao vazios das formas de texto",
    "limitacoes": [
        "Nao resolve toda a cascata de estilos.",
        "Nao inclui integralmente tabelas e graficos.",
        "Nao substitui inspecao visual renderizada."
    ],
    "data_utc": datetime.now(timezone.utc).isoformat()
}

produtos = {
    "006_resumo_tipografia_complementar.json": resumo,
    "007_inventario_paragrafos.json": registros
}

for nome, dados in produtos.items():

    caminho = DESTINO / nome

    caminho.write_text(
        json.dumps(dados, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

    print("Exportado:", nome)

print("\n=== RESULTADOS TIPOGRAFICOS ===")
print(json.dumps(resumo, ensure_ascii=False, indent=4))

if len(registros) != 288:
    raise RuntimeError("Quantidade inesperada de paragrafos.")

if fontes.get("Aptos", 0) != 288:
    raise RuntimeError("Tipografia diferente da esperada.")

print("\nAUDITORIA COMPLEMENTAR: APROVADA")
