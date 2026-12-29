"""
PICV CEPAGRI / UNICAMP

Auditoria estrutural da identidade visual
da apresentacao de referencia da Fase 02.

Versao: 1.0.0

Leitura nao destrutiva da apresentacao.
"""

from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

import hashlib
import json
import zipfile
import xml.etree.ElementTree as ET

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE


# ==========================================================
# 1. CONFIGURACAO
# ==========================================================

ROOT = Path(__file__).resolve().parents[2]

TEMPLATE_DIR = ROOT / "templates" / "presentations"

ARQUIVO_REFERENCIA = (
    TEMPLATE_DIR / "Referencia_Visual_Fase_02.pptx"
)

ARQUIVO_ORIGINAL = (
    ROOT / "reports" / "presentations"
    / "Apresentacao_Fase_02_PICV.pptx"
)

AUDITORIA_DIR = TEMPLATE_DIR / "audit"

AUDITORIA_DIR.mkdir(parents=True, exist_ok=True)

EMU_POR_POLEGADA = 914400

SHA256_ESPERADO = (
    "0094B5923FFC175B7F4D80B88440D91F4"
    "D4598F9F50D0B91AF5A800885BBF624"
)

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main"
}


# ==========================================================
# 2. FUNCOES AUXILIARES
# ==========================================================

def calcular_sha256(caminho):

    sha = hashlib.sha256()

    with caminho.open("rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1024 * 1024), b""):
            sha.update(bloco)

    return sha.hexdigest().upper()


def polegadas(valor):

    if valor is None:
        return None

    return round(valor / EMU_POR_POLEGADA, 4)


def obter_cor(cor):

    try:

        if cor.type is None:
            return None

        try:
            return f"#{cor.rgb}"
        except (AttributeError, ValueError):
            pass

        try:
            return f"TEMA:{cor.theme_color}"
        except (AttributeError, ValueError):
            pass

        return f"TIPO:{cor.type}"

    except (AttributeError, ValueError, TypeError):
        return None


def obter_preenchimento(objeto):

    try:

        preenchimento = objeto.fill

        if preenchimento.type is None:
            return None

        return obter_cor(preenchimento.fore_color)

    except (AttributeError, ValueError, TypeError):
        return None


def obter_contorno(objeto):

    try:
        return obter_cor(objeto.line.color)

    except (AttributeError, ValueError, TypeError):
        return None


def percorrer_formas(formas):

    for forma in formas:

        yield forma

        if forma.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from percorrer_formas(forma.shapes)


def salvar_json(caminho, conteudo):

    with caminho.open("w", encoding="utf-8") as arquivo:

        json.dump(
            conteudo,
            arquivo,
            ensure_ascii=False,
            indent=4
        )


# ==========================================================
# 3. VERIFICACAO DA REFERENCIA
# ==========================================================

print("=" * 70)
print("AUDITORIA DA IDENTIDADE VISUAL - FASE 02")
print("=" * 70)

assert ARQUIVO_REFERENCIA.is_file(), (
    "Referencia visual nao localizada."
)

assert ARQUIVO_ORIGINAL.is_file(), (
    "Apresentacao original nao localizada."
)

hash_antes = calcular_sha256(ARQUIVO_REFERENCIA)
hash_original = calcular_sha256(ARQUIVO_ORIGINAL)

assert hash_antes == hash_original, (
    "A referencia visual difere do original."
)

assert hash_antes == SHA256_ESPERADO, (
    "A assinatura difere da referencia aprovada."
)

prs = Presentation(str(ARQUIVO_REFERENCIA))

assert len(prs.slides) == 28, (
    "Quantidade inesperada de slides."
)

largura = polegadas(prs.slide_width)
altura = polegadas(prs.slide_height)

proporcao = prs.slide_width / prs.slide_height

assert abs(proporcao - 16 / 9) < 0.001, (
    "Proporcao diferente de 16:9."
)

print(f"Slides: {len(prs.slides)}")
print(f"Dimensoes: {largura} x {altura} pol")
print(f"Proporcao: {proporcao:.6f}")
print("Integridade inicial: CONFIRMADA")


# ==========================================================
# 4. CONTADORES
# ==========================================================

fontes = Counter()
tamanhos_fontes = Counter()

cores_texto = Counter()
cores_preenchimento = Counter()
cores_contorno = Counter()

tipos_formas = Counter()
tipos_graficos = Counter()
layouts_utilizados = Counter()

inventario_slides = []
inventario_elementos = []
inventario_textos = []

total_graficos = 0
total_tabelas = 0
total_imagens = 0
total_notas = 0


# ==========================================================
# 5. AUDITORIA INDIVIDUAL DOS SLIDES
# ==========================================================

for numero_slide, slide in enumerate(prs.slides, start=1):

    layout = slide.slide_layout.name
    layouts_utilizados[layout] += 1

    formas = list(percorrer_formas(slide.shapes))

    textos_slide = []
    graficos_slide = 0
    tabelas_slide = 0
    imagens_slide = 0

    notas = ""

    if slide.has_notes_slide:

        notas_frame = slide.notes_slide.notes_text_frame

        if notas_frame is not None:
            notas = notas_frame.text.strip()

    if notas:
        total_notas += 1

    for numero_forma, forma in enumerate(formas, start=1):

        tipo_forma = str(forma.shape_type)
        tipos_formas[tipo_forma] += 1

        preenchimento = obter_preenchimento(forma)
        contorno = obter_contorno(forma)

        if preenchimento:
            cores_preenchimento[preenchimento] += 1

        if contorno:
            cores_contorno[contorno] += 1

        elemento = {
            "slide": numero_slide,
            "elemento": numero_forma,
            "nome": forma.name,
            "tipo": tipo_forma,
            "x_pol": polegadas(forma.left),
            "y_pol": polegadas(forma.top),
            "largura_pol": polegadas(forma.width),
            "altura_pol": polegadas(forma.height),
            "preenchimento": preenchimento,
            "contorno": contorno,
            "texto": None,
            "grafico": None,
            "tabela": None
        }

        # Textos

        if forma.has_text_frame:

            texto = forma.text.strip()
            elemento["texto"] = texto

            if texto:
                textos_slide.append(texto)

            for paragrafo in forma.text_frame.paragraphs:

                for run in paragrafo.runs:

                    if not run.text.strip():
                        continue

                    fonte = run.font

                    nome_fonte = fonte.name

                    tamanho = (
                        fonte.size.pt
                        if fonte.size is not None
                        else None
                    )

                    cor = obter_cor(fonte.color)

                    if nome_fonte:
                        fontes[nome_fonte] += 1

                    if tamanho is not None:
                        tamanhos_fontes[tamanho] += 1

                    if cor:
                        cores_texto[cor] += 1

                    inventario_textos.append({
                        "slide": numero_slide,
                        "elemento": numero_forma,
                        "texto": run.text,
                        "fonte_explicita": nome_fonte,
                        "tamanho_explicito_pt": tamanho,
                        "negrito": fonte.bold,
                        "italico": fonte.italic,
                        "cor_explicita": cor
                    })

        # Graficos

        if forma.has_chart:

            grafico = forma.chart
            tipo_grafico = str(grafico.chart_type)

            tipos_graficos[tipo_grafico] += 1

            graficos_slide += 1
            total_graficos += 1

            elemento["grafico"] = {
                "tipo": tipo_grafico,
                "quantidade_series": len(grafico.series)
            }

        # Tabelas

        if forma.has_table:

            tabela = forma.table

            tabelas_slide += 1
            total_tabelas += 1

            elemento["tabela"] = {
                "linhas": len(tabela.rows),
                "colunas": len(tabela.columns),
                "conteudo": [
                    [celula.text for celula in linha.cells]
                    for linha in tabela.rows
                ]
            }

        # Imagens

        if forma.shape_type == MSO_SHAPE_TYPE.PICTURE:

            imagens_slide += 1
            total_imagens += 1

        inventario_elementos.append(elemento)

    inventario_slides.append({
        "slide": numero_slide,
        "layout": layout,
        "elementos": len(formas),
        "graficos": graficos_slide,
        "tabelas": tabelas_slide,
        "imagens": imagens_slide,
        "fundo_explicito": obter_preenchimento(slide.background),
        "textos": textos_slide,
        "notas_apresentador": notas
    })

    print(
        f"Slide {numero_slide:02d} | "
        f"Elementos: {len(formas):02d} | "
        f"Graficos: {graficos_slide} | "
        f"Tabelas: {tabelas_slide} | "
        f"Imagens: {imagens_slide}"
    )


# ==========================================================
# 6. EXTRACAO DOS TEMAS POWERPOINT
# ==========================================================

temas = []

with zipfile.ZipFile(ARQUIVO_REFERENCIA, "r") as pacote:

    arquivos_tema = sorted(
        nome for nome in pacote.namelist()
        if nome.startswith("ppt/theme/theme")
        and nome.endswith(".xml")
    )

    for nome in arquivos_tema:

        raiz = ET.fromstring(pacote.read(nome))

        esquema_cores = raiz.find(
            ".//a:clrScheme", NS
        )

        esquema_fontes = raiz.find(
            ".//a:fontScheme", NS
        )

        cores_tema = {}

        if esquema_cores is not None:

            for item in esquema_cores:

                chave = item.tag.split("}")[-1]

                for cor in item:

                    valor = (
                        cor.attrib.get("lastClr")
                        or cor.attrib.get("val")
                    )

                    cores_tema[chave] = valor

        fontes_tema = {}

        if esquema_fontes is not None:

            for categoria in ["majorFont", "minorFont"]:

                fonte_latin = esquema_fontes.find(
                    f"a:{categoria}/a:latin", NS
                )

                if fonte_latin is not None:

                    fontes_tema[categoria] = (
                        fonte_latin.attrib.get("typeface")
                    )

        temas.append({
            "arquivo": nome,
            "nome": raiz.attrib.get("name"),
            "cores": cores_tema,
            "fontes": fontes_tema
        })


# ==========================================================
# 7. VERIFICACAO FINAL DE INTEGRIDADE
# ==========================================================

hash_depois = calcular_sha256(ARQUIVO_REFERENCIA)
hash_original_depois = calcular_sha256(ARQUIVO_ORIGINAL)

integridade_preservada = (
    hash_antes
    == hash_depois
    == hash_original
    == hash_original_depois
)

assert integridade_preservada, (
    "A integridade da referencia nao foi preservada."
)


# ==========================================================
# 8. CONSOLIDACAO DOS RESULTADOS
# ==========================================================

resumo = {
    "auditoria_id": "AUD-VIS-PICV-001",
    "versao_script": "1.0.0",
    "fase_referencia": 2,
    "arquivo": ARQUIVO_REFERENCIA.name,
    "caminho_relativo": str(
        ARQUIVO_REFERENCIA.relative_to(ROOT)
    ),
    "sha256": hash_antes,
    "integridade_preservada": integridade_preservada,
    "quantidade_slides": len(prs.slides),
    "largura_pol": largura,
    "altura_pol": altura,
    "proporcao": "16:9",
    "total_elementos": len(inventario_elementos),
    "total_graficos": total_graficos,
    "total_tabelas": total_tabelas,
    "total_imagens": total_imagens,
    "slides_com_notas": total_notas,
    "fontes_explicitas": dict(fontes.most_common()),
    "tamanhos_explicitos_pt": dict(
        tamanhos_fontes.most_common()
    ),
    "cores_texto": dict(cores_texto.most_common()),
    "cores_preenchimento": dict(
        cores_preenchimento.most_common()
    ),
    "cores_contorno": dict(
        cores_contorno.most_common()
    ),
    "tipos_formas": dict(tipos_formas.most_common()),
    "tipos_graficos": dict(
        tipos_graficos.most_common()
    ),
    "layouts_utilizados": dict(
        layouts_utilizados.most_common()
    ),
    "temas": temas,
    "inspecao_visual_renderizada": False,
    "limitacoes": [
        "Fontes e cores explicitas nao representam "
        "necessariamente todos os estilos efetivos.",

        "Estilos herdados podem depender dos temas, "
        "mestres, layouts e paragrafos.",

        "A tipografia interna de tabelas e graficos "
        "nao foi integralmente inventariada.",

        "Coordenadas de elementos agrupados podem "
        "estar no sistema local do grupo.",

        "A auditoria estrutural nao confirma ausencia "
        "de sobreposicoes ou cortes de texto.",

        "A frequencia de cores e fontes nao determina "
        "isoladamente sua funcao editorial."
    ],
    "data_auditoria_utc": datetime.now(
        timezone.utc
    ).isoformat()
}


# ==========================================================
# 9. EXPORTACAO
# ==========================================================

produtos = {
    "001_resumo_identidade_visual.json": resumo,
    "002_inventario_slides.json": inventario_slides,
    "003_inventario_elementos.json": inventario_elementos,
    "004_inventario_tipografico.json": inventario_textos,
    "005_temas_powerpoint.json": temas
}

for nome, conteudo in produtos.items():

    destino = AUDITORIA_DIR / nome

    salvar_json(destino, conteudo)

    print(f"Exportado: {destino.name}")


# ==========================================================
# 10. RESUMO FINAL
# ==========================================================

print("\n" + "=" * 70)
print("RESUMO DA AUDITORIA VISUAL")
print("=" * 70)

print(f"Slides: {len(prs.slides)}")
print(f"Elementos: {len(inventario_elementos)}")
print(f"Graficos: {total_graficos}")
print(f"Tabelas: {total_tabelas}")
print(f"Imagens: {total_imagens}")
print(f"Slides com notas: {total_notas}")

contadores = {
    "FONTES EXPLICITAS": fontes,
    "TAMANHOS EXPLICITOS": tamanhos_fontes,
    "CORES DE TEXTO": cores_texto,
    "CORES DE PREENCHIMENTO": cores_preenchimento,
    "CORES DE CONTORNO": cores_contorno,
    "TIPOS DE GRAFICOS": tipos_graficos,
    "LAYOUTS UTILIZADOS": layouts_utilizados
}

for titulo, contador in contadores.items():

    print(f"\n{titulo}:")

    for item, quantidade in contador.most_common():
        print(f"  {item}: {quantidade}")

print(f"\nSHA-256: {hash_depois}")
print(f"Integridade preservada: {integridade_preservada}")
print(f"Produtos exportados: {len(produtos)}")

print("\nAUDITORIA ESTRUTURAL: CONCLUIDA")
print("INSPECAO VISUAL RENDERIZADA: PENDENTE")
print("IDENTIDADE VISUAL OFICIAL: PENDENTE CONSOLIDACAO")
