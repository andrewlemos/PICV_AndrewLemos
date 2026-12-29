from pathlib import Path
import json

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "templates" / "presentations"

DESIGN = json.loads(
    (BASE / "design_system.json").read_text(encoding="utf-8-sig")
)

PALETA = DESIGN["paleta"]
TIPO = DESIGN["tipografia"]

W = DESIGN["formato"]["largura_emu"] / 914400
H = DESIGN["formato"]["altura_emu"] / 914400

M = 0.55
CW = W - 2 * M
TOP = 2.05
BOTTOM = 6.82


def rgb(cor):
    return RGBColor.from_string(
        PALETA.get(cor, cor).lstrip("#")
    )


def retangulo(slide, x, y, w, h, cor, borda=None):

    s = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y),
        Inches(w), Inches(h)
    )

    s.fill.solid()
    s.fill.fore_color.rgb = rgb(cor)

    if borda:
        s.line.color.rgb = rgb(borda)
        s.line.width = Pt(0.7)
    else:
        s.line.fill.background()

    return s


def texto(slide, valor, x, y, w, h,
          tamanho=19, cor="texto_principal",
          negrito=False, centro=False):

    caixa = slide.shapes.add_textbox(
        Inches(x), Inches(y),
        Inches(w), Inches(h)
    )

    tf = caixa.text_frame
    tf.clear()
    tf.word_wrap = True

    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)

    tf.vertical_anchor = MSO_ANCHOR.TOP

    for i, linha in enumerate(str(valor).split("\n")):

        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()

        p.text = linha
        p.font.name = TIPO["familia"]
        p.font.size = Pt(tamanho)
        p.font.bold = negrito
        p.font.color.rgb = rgb(cor)
        p.space_after = Pt(2)

        if centro:
            p.alignment = PP_ALIGN.CENTER

    return caixa


def fundo(slide, cor):

    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb(cor)


def painel(slide, x, y, w, h):

    retangulo(slide, x, y, w, h, "cartao", "divisores")


def cabecalho(slide, dados, numero, total):

    fundo(slide, "fundo")

    retangulo(slide, 0, 0, W, 0.14, "destaque")

    texto(
        slide,
        "PICV  |  CEPAGRI / UNICAMP",
        M, 0.28, CW, 0.28,
        12, "destaque", True
    )

    texto(
        slide, dados["titulo"],
        M, 0.78, CW, 0.70,
        32, "institucional", True
    )

    texto(
        slide, dados.get("subtitulo", dados["secao"]),
        M, 1.48, CW, 0.45,
        15, "texto_secundario"
    )

    retangulo(
        slide, M, 7.02, CW, 0.012, "divisores"
    )

    fontes = dados.get("fontes", [])

    fonte = " | ".join(
        f"{f['arquivo']}: {f['localizador']}"
        for f in fontes
    )

    texto(
        slide, fonte,
        M, 7.10, CW - 0.95, 0.30,
        10, "texto_secundario"
    )

    texto(
        slide, f"{numero:02d}/{total:02d}",
        W - M - 0.85, 7.10, 0.85, 0.30,
        10, "texto_secundario", False, True
    )


def indicadores(slide, itens, y=TOP, altura=1.55):

    if not 1 <= len(itens) <= 4:
        raise ValueError("Utilize de 1 a 4 indicadores.")

    gap = 0.16
    largura = (CW - gap * (len(itens) - 1)) / len(itens)

    for i, item in enumerate(itens):

        x = M + i * (largura + gap)

        painel(slide, x, y, largura, altura)

        retangulo(
            slide, x, y, 0.055, altura, "destaque"
        )

        texto(
            slide, item["valor"],
            x + 0.18, y + 0.12,
            largura - 0.36, 0.70,
            (27 if len(str(item["valor"])) > 6 else 33), "destaque", True
        )

        texto(
            slide, item["rotulo"],
            x + 0.18, y + 0.84,
            largura - 0.36, altura - 0.90,
            15, "texto_secundario"
        )


def tabela(slide, dados, x=M, y=TOP,
           w=CW, h=4.55):

    cab = dados["cabecalhos"]
    linhas = dados["linhas"]

    if not cab or not linhas:
        raise ValueError("Tabela vazia.")

    if any(len(linha) != len(cab) for linha in linhas):
        raise ValueError("Tabela com dimensoes inconsistentes.")

    if len(linhas) > 8:
        raise ValueError("Divida a tabela em slides adicionais.")

    if len(cab) > 6:
        raise ValueError("Tabela com excesso de colunas.")

    t = slide.shapes.add_table(
        len(linhas) + 1, len(cab),
        Inches(x), Inches(y), Inches(w), Inches(h)
    ).table

    for i, linha in enumerate([cab] + linhas):

        for j, valor in enumerate(linha):

            c = t.cell(i, j)

            c.text = str(valor)

            c.margin_left = Inches(0.09)
            c.margin_right = Inches(0.09)
            c.margin_top = Inches(0.05)
            c.margin_bottom = Inches(0.05)

            c.fill.solid()

            c.fill.fore_color.rgb = rgb(
                "institucional" if i == 0 else
                ("#E5EFF0" if i % 2 == 0 else "cartao")
            )

            c.vertical_anchor = MSO_ANCHOR.MIDDLE

            for p in c.text_frame.paragraphs:

                p.font.name = TIPO["familia"]
                p.font.size = Pt(15)
                p.font.bold = i == 0
                p.font.color.rgb = rgb(
                    "cartao" if i == 0 else "texto_principal"
                )

    return t


def grafico(slide, dados, x=M, y=TOP,
            w=8.0, h=4.65):

    tipos = {
        "colunas": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "barras": XL_CHART_TYPE.BAR_CLUSTERED,
        "linhas": XL_CHART_TYPE.LINE_MARKERS
    }

    cd = CategoryChartData()
    cd.categories = dados["categorias"]

    if not cd.categories:
        raise ValueError("Grafico sem categorias.")

    for serie in dados["series"]:

        if len(serie["valores"]) != len(dados["categorias"]):
            raise ValueError("Serie com dimensoes inconsistentes.")

        cd.add_series(
            serie["nome"], serie["valores"]
        )

    ch = slide.shapes.add_chart(
        tipos[dados["tipo"]],
        Inches(x), Inches(y),
        Inches(w), Inches(h), cd
    ).chart

    ch.has_title = False
    ch.has_legend = len(dados["series"]) > 1

    if ch.has_legend:

        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = True
        ch.legend.font.size = Pt(12)
        ch.legend.font.name = TIPO["familia"]

    ch.category_axis.tick_labels.font.size = Pt(12)
    ch.value_axis.tick_labels.font.size = Pt(12)

    if dados.get("unidade"):

        ch.value_axis.has_title = True

        ch.value_axis.axis_title.text_frame.text = dados["unidade"]

    cores = [
        "destaque", "grafico_secundario",
        "grafico_terciario", "institucional"
    ]

    for i, serie in enumerate(ch.series):

        cor = rgb(cores[i % len(cores)])

        if dados["tipo"] == "linhas":

            serie.format.line.color.rgb = cor
            serie.format.line.width = Pt(2.2)

        else:

            serie.format.fill.solid()
            serie.format.fill.fore_color.rgb = cor

    return ch


def figura(slide, arquivo, x, y, w, h, descricao):

    from PIL import Image

    caminho = Path(arquivo)

    if not caminho.is_absolute():
        caminho = ROOT / caminho

    if not caminho.is_file():
        raise FileNotFoundError(caminho)

    with Image.open(caminho) as img:
        iw, ih = img.size

    escala = min(w / iw, h / ih)

    fw = iw * escala
    fh = ih * escala

    pic = slide.shapes.add_picture(
        str(caminho),
        Inches(x + (w - fw) / 2),
        Inches(y + (h - fh) / 2),
        Inches(fw), Inches(fh)
    )

    pic._element.xpath(".//p:cNvPr")[0].set(
        "descr", descricao
    )

    return pic


def lista_paineis(slide, itens):

    if not 1 <= len(itens) <= 4:
        raise ValueError("Utilize de 1 a 4 itens por slide.")

    gap = 0.13
    h = (BOTTOM - TOP - gap * (len(itens) - 1)) / len(itens)

    for i, item in enumerate(itens):

        y = TOP + i * (h + gap)

        painel(slide, M, y, CW, h)

        texto(
            slide, item["titulo"],
            M + 0.18, y + 0.13,
            3.0, h - 0.23,
            19, "destaque", True
        )

        texto(
            slide, item["texto"],
            M + 3.35, y + 0.13,
            CW - 3.55, h - 0.23,
            17
        )


def discussao(slide, valor, x, y, w, h):

    painel(slide, x, y, w, h)

    texto(
        slide, "Interpretação",
        x + 0.18, y + 0.18,
        w - 0.36, 0.42,
        19, "destaque", True
    )

    texto(
        slide, valor,
        x + 0.18, y + 0.75,
        w - 0.36, h - 0.95,
        17
    )


# ==========================================================
# IMPLEMENTACAO DOS 12 LAYOUTS
# ==========================================================

def aplicar_layout(slide, d, numero, total):

    c = d["conteudo"]
    layout = d["layout"]

    if layout == "L01":

        fundo(slide, "institucional")

        retangulo(slide, 0, 0, 0.18, H, "destaque")

        texto(
            slide,
            "PROGRAMA DE INICIAÇÃO CIENTÍFICA VOLUNTÁRIA",
            0.78, 0.55, W - 1.55, 0.45,
            14, "contraste_suave", True
        )

        texto(
            slide, d["titulo"],
            0.78, 1.25, W - 1.55, 2.45,
            48, "cartao", True
        )

        texto(
            slide, d.get("subtitulo", ""),
            0.78, 3.95, W - 1.55, 0.90,
            23, "complementar"
        )

        texto(
            slide,
            c["autoria"] + "\n" + c["orientacao"],
            0.78, 5.15, W - 1.55, 1.35,
            17, "cartao"
        )

        texto(
            slide, "PICV | CEPAGRI / UNICAMP",
            0.78, 7.03, W - 1.55, 0.30,
            12, "contraste_suave"
        )

    else:

        cabecalho(slide, d, numero, total)

        if layout == "L02":

            indicadores(slide, c["indicadores"])

            discussao(
                slide, c["interpretacao"],
                M, 3.85, CW, 2.90
            )

        elif layout == "L03":

            lista_paineis(slide, c["etapas"])

        elif layout == "L04":

            tabela(slide, c["tabela"])

        elif layout == "L05":

            gw = CW * 0.66

            grafico(
                slide, c["grafico"],
                M, TOP, gw, 4.70
            )

            discussao(
                slide, c["interpretacao"],
                M + gw + 0.18, TOP,
                CW - gw - 0.18, 4.70
            )

        elif layout == "L06":

            indicadores(slide, c["indicadores"], TOP, 1.45)

            tabela(
                slide, c["tabela"],
                M, 3.72, CW, 3.02
            )

        elif layout == "L07":

            texto(
                slide, c["conclusao"],
                M, TOP, CW, 1.55,
                25, "institucional", True
            )

            discussao(
                slide,
                "\n".join(c["questoes"]),
                M, 3.85, CW, 2.85
            )

        elif layout == "L08":

            gw = CW * 0.72

            figura(
                slide, c["figura"],
                M, TOP, gw, 4.15,
                c["legenda"]
            )

            texto(
                slide, c["legenda"],
                M, 6.25, gw, 0.48,
                12, "texto_secundario"
            )

            discussao(
                slide, c["interpretacao"],
                M + gw + 0.18, TOP,
                CW - gw - 0.18, 4.70
            )

        elif layout == "L09":

            pw = (CW - 0.18) / 2

            for i, chave in enumerate(["painel_a", "painel_b"]):

                p = c[chave]
                x = M + i * (pw + 0.18)

                painel(slide, x, TOP, pw, 3.45)

                texto(
                    slide, p["titulo"],
                    x + 0.15, TOP + 0.12,
                    pw - 0.30, 0.45,
                    19, "destaque", True
                )

                if p.get("figura"):

                    figura(
                        slide, p["figura"],
                        x + 0.15, TOP + 0.65,
                        pw - 0.30, 2.60,
                        p.get("descricao", p["titulo"])
                    )

                else:

                    texto(
                        slide, p["texto"],
                        x + 0.15, TOP + 0.75,
                        pw - 0.30, 2.50, 19
                    )

            texto(
                slide, c["interpretacao"],
                M, 5.70, CW, 1.05,
                17
            )

        elif layout == "L10":

            lista_paineis(
                slide,
                [
                    {
                        "titulo": e["data"],
                        "texto": e["descricao"]
                    }
                    for e in c["eventos"]
                ]
            )

        elif layout == "L11":

            painel(slide, M, TOP, CW, 1.25)

            texto(
                slide, c["equacao"],
                M + 0.20, TOP + 0.28,
                CW - 0.40, 0.75,
                30, "institucional", True, True
            )

            texto(
                slide, "\n".join(c["variaveis"]),
                M, 3.55, CW, 1.40, 19
            )

            discussao(
                slide, c["interpretacao"],
                M, 5.05, CW, 1.70
            )

        elif layout == "L12":

            lista_paineis(
                slide,
                [
                    {
                        "titulo": "Evidências",
                        "texto": "\n".join(c["evidencias"])
                    },
                    {
                        "titulo": "Hipóteses",
                        "texto": "\n".join(c["hipoteses"])
                    },
                    {
                        "titulo": "Limitações",
                        "texto": "\n".join(c["limitacoes"])
                    }
                ]
            )

        else:

            raise ValueError(f"Layout desconhecido: {layout}")

    slide.notes_slide.notes_text_frame.text = (
        d["notas_apresentador"]
    )


def gerar(especificacao, destino):

    prs = Presentation()

    prs.slide_width = DESIGN["formato"]["largura_emu"]
    prs.slide_height = DESIGN["formato"]["altura_emu"]

    slides = especificacao["slides"]

    if not slides:
        raise ValueError("Apresentacao vazia.")

    ids = [s["id"] for s in slides]

    if len(ids) != len(set(ids)):
        raise ValueError("Identificadores duplicados.")

    for numero, dados in enumerate(slides, 1):

        slide = prs.slides.add_slide(prs.slide_layouts[6])

        aplicar_layout(
            slide, dados, numero, len(slides)
        )

        print(
            f"Slide {numero:02d}: "
            f"{dados['layout']} - {dados['titulo']}"
        )

    destino = Path(destino)

    destino.parent.mkdir(parents=True, exist_ok=True)

    prs.save(str(destino))

    return destino
