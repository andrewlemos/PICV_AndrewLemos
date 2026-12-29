"""
PICV CEPAGRI / UNICAMP
Sistema de padronizacao de apresentacoes cientificas.

Versao: 1.0.0
Estado: proposta tecnica para aprovacao.

Nao modifica apresentacoes ou produtos cientificos.
"""

from pathlib import Path
from datetime import datetime, timezone
from importlib.metadata import version
import hashlib
import json
import zipfile

from pptx import Presentation

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "templates" / "presentations"
AUDIT = BASE / "audit"

REF = BASE / "Referencia_Visual_Fase_02.pptx"

ORIGINAL = (
    ROOT / "reports" / "presentations"
    / "Apresentacao_Fase_02_PICV.pptx"
)

SHA_ESPERADO = (
    "0094B5923FFC175B7F4D80B88440D91F4"
    "D4598F9F50D0B91AF5A800885BBF624"
)

VERSAO = "1.0.0"

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def exigir(condicao, mensagem):
    if not condicao:
        raise RuntimeError(mensagem)

def ler_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def salvar_json(path, dados):
    path.write_text(
        json.dumps(dados, ensure_ascii=False, indent=4),
        encoding="utf-8"
    )

# ==========================================================
# 1. VALIDAR AS FONTES DA PADRONIZACAO
# ==========================================================

print("=== VALIDACAO DAS FONTES ===")

exigir(REF.is_file(), "Referencia ausente.")
exigir(ORIGINAL.is_file(), "Original ausente.")

hash_antes = sha256(REF)

exigir(
    hash_antes == SHA_ESPERADO == sha256(ORIGINAL),
    "Divergencia na referencia."
)

estrutural = ler_json(
    AUDIT / "001_resumo_identidade_visual.json"
)

tipografia = ler_json(
    AUDIT / "006_resumo_tipografia_complementar.json"
)

render = ler_json(
    AUDIT / "008_validacao_renderizacao.json"
)

exigir(
    estrutural["sha256"] == SHA_ESPERADO,
    "Auditoria estrutural divergente."
)

exigir(
    tipografia["sha256_referencia"] == SHA_ESPERADO,
    "Auditoria tipografica divergente."
)

exigir(
    tipografia["fontes_paragrafos"].get("Aptos") == 288,
    "Tipografia inesperada."
)

exigir(
    render["slides_png_validados"] == 28
    and render["paginas_pdf"] == 28,
    "Renderizacao incompleta."
)

for registro in render["slides"]:
    arquivo = AUDIT / "renderizacao" / registro["arquivo"]

    exigir(
        arquivo.is_file(),
        f"PNG ausente: {arquivo.name}"
    )

    exigir(
        sha256(arquivo) == registro["sha256"],
        f"PNG divergente: {arquivo.name}"
    )

pdf = AUDIT / "renderizacao" / "Referencia_Visual_Fase_02.pdf"

exigir(
    sha256(pdf) == render["pdf_sha256"],
    "PDF renderizado divergente."
)

prs = Presentation(str(REF))

exigir(len(prs.slides) == 28, "Quantidade de slides divergente.")

print("Referencia: APROVADA")
print("Auditoria tipografica: APROVADA")
print("Integridade da renderizacao: 29/29")

# ==========================================================
# 2. SISTEMA DE DESIGN
# ==========================================================

design = {
    "id": "PICV-DESIGN-SYSTEM",
    "versao": VERSAO,
    "status": "PROPOSTA_PARA_APROVACAO",
    "referencia": {
        "fase": 2,
        "arquivo": REF.name,
        "sha256": SHA_ESPERADO,
        "slides": 28
    },
    "formato": {
        "proporcao": "16:9",
        "largura_emu": int(prs.slide_width),
        "altura_emu": int(prs.slide_height),
        "largura_pol": round(prs.slide_width / 914400, 6),
        "altura_pol": round(prs.slide_height / 914400, 6)
    },
    "paleta": {
        "institucional": "#163449",
        "destaque": "#087E83",
        "texto_principal": "#203B4B",
        "texto_secundario": "#536B78",
        "contraste_suave": "#A8D9D7",
        "complementar": "#D7E7E9",
        "divisores": "#CBD8DC",
        "fundo": "#F5F8F8",
        "cartao": "#FFFFFF",
        "grafico_secundario": "#6C98AB",
        "grafico_terciario": "#B66B40"
    },
    "tipografia": {
        "familia": "Aptos",
        "capa_pt": 48,
        "titulo_pt": 32,
        "indicador_pt": 33,
        "destaque_pt": 25,
        "corpo_pt": 19,
        "corpo_alternativo_pt": 21,
        "complementar_pt": 17,
        "subtitulo_pt": 15,
        "tabela_pt": 15,
        "institucional_pt": 12,
        "rodape_pt": 10,
        "minimo_corpo_pt": 17,
        "minimo_tabela_pt": 14,
        "minimo_rodape_pt": 10
    },
    "geometria_proposta_pol": {
        "margem_esquerda": 0.55,
        "margem_direita": 0.55,
        "faixa_superior_altura": 0.14,
        "faixa_capa_largura": 0.18,
        "identificacao_y": 0.28,
        "titulo_y": 0.78,
        "subtitulo_y": 1.48,
        "conteudo_y": 2.10,
        "conteudo_limite_inferior": 6.88,
        "linha_rodape_y": 7.02,
        "rodape_y": 7.10,
        "espacamento_cartoes": 0.16,
        "padding_cartoes": 0.18
    },
    "componentes": {
        "cartoes": {
            "fundo": "#FFFFFF",
            "contorno": "#CBD8DC",
            "faixa_destaque": "#087E83",
            "cantos": "retos",
            "sombra": "discreta_opcional"
        },
        "tabelas": {
            "cabecalho_fundo": "#163449",
            "cabecalho_texto": "#FFFFFF",
            "linhas_alternadas": True,
            "fundo_alternativo": "#E5EFF0"
        },
        "graficos": {
            "preferir_nativos_quando_adequado": True,
            "preservar_figuras_cientificas": True,
            "efeitos_3d": False,
            "legendas_sem_sobreposicao": True,
            "unidades_obrigatorias_quando_aplicaveis": True,
            "denominadores_quando_aplicaveis": True
        },
        "rodape": {
            "fonte_cientifica": True,
            "numero_slide": True,
            "linha_divisoria": True
        }
    },
    "acessibilidade": {
        "contraste_texto_normal_minimo": 4.5,
        "contraste_texto_grande_minimo": 3.0,
        "informacao_nao_dependente_apenas_de_cor": True,
        "texto_alternativo_figuras": True
    },
    "decisoes": [
        "Paleta principal e tipografia derivadas da referencia.",
        "Geometria definida como proposta para os novos layouts.",
        "Cores auxiliares de graficos e tabelas sao propostas.",
        "Tamanhos minimos sao regras editoriais propostas.",
        "A aprovacao depende dos slides de demonstracao."
    ]
}

# ==========================================================
# 3. CATALOGO DE LAYOUTS
# ==========================================================

def layout(id_, nome, origem, slides, finalidade, campos):
    return {
        "id": id_,
        "nome": nome,
        "origem": origem,
        "slides_referencia": slides,
        "finalidade": finalidade,
        "campos_especificos": campos
    }

layouts = [
    layout(
        "L01", "Capa institucional", "REFERENCIA",
        [1],
        "Identificar projeto, fase, autoria e orientacao.",
        ["titulo", "subtitulo", "autoria", "orientacao"]
    ),
    layout(
        "L02", "Indicadores e interpretacao", "REFERENCIA",
        [2, 7, 12, 17, 20, 22],
        "Comunicar resultados quantitativos centrais.",
        ["indicadores", "interpretacao"]
    ),
    layout(
        "L03", "Metodos e procedimentos", "REFERENCIA",
        [3, 5, 6, 26, 27],
        "Organizar etapas, criterios e decisoes.",
        ["etapas"]
    ),
    layout(
        "L04", "Tabela cientifica", "REFERENCIA",
        [4, 8, 9, 10, 14, 18, 24],
        "Apresentar comparacoes e resultados tabulares.",
        ["tabela"]
    ),
    layout(
        "L05", "Grafico e discussao", "REFERENCIA",
        [11, 13, 15, 16, 19, 21, 23],
        "Relacionar evidencia quantitativa e interpretacao.",
        ["grafico", "interpretacao"]
    ),
    layout(
        "L06", "Validacao e integridade", "REFERENCIA",
        [25],
        "Demonstrar testes e integridade computacional.",
        ["indicadores", "tabela"]
    ),
    layout(
        "L07", "Conclusoes e discussao", "REFERENCIA",
        [28],
        "Sintetizar contribuicoes e encaminhamentos.",
        ["conclusao", "questoes"]
    ),
    layout(
        "L08", "Figura cientifica", "PROPOSTO",
        [],
        "Exibir figura produzida pela pesquisa.",
        ["figura", "legenda", "interpretacao"]
    ),
    layout(
        "L09", "Comparacao cientifica", "PROPOSTO",
        [],
        "Comparar instrumentos, resultados ou figuras.",
        ["painel_a", "painel_b", "interpretacao"]
    ),
    layout(
        "L10", "Linha do tempo", "PROPOSTO",
        [],
        "Organizar eventos e descontinuidades historicas.",
        ["eventos"]
    ),
    layout(
        "L11", "Fundamentacao matematica", "PROPOSTO",
        [],
        "Explicar equacoes, variaveis e hipoteses.",
        ["equacao", "variaveis", "interpretacao"]
    ),
    layout(
        "L12", "Evidencias e hipoteses", "PROPOSTO",
        [],
        "Distinguir registros documentais e inferencias.",
        ["evidencias", "hipoteses", "limitacoes"]
    )
]

catalogo = {
    "id": "PICV-LAYOUT-CATALOG",
    "versao": VERSAO,
    "status": "PROPOSTA_PARA_APROVACAO",
    "layouts": layouts
}

# ==========================================================
# 4. ESQUEMA DAS ESPECIFICACOES DE APRESENTACAO
# ==========================================================

campos_layout = sorted({
    campo
    for item in layouts
    for campo in item["campos_especificos"]
})

propriedades_slide = {
    "id": {"type": "string", "minLength": 1},
    "layout": {
        "type": "string",
        "enum": [item["id"] for item in layouts]
    },
    "secao": {"type": "string", "minLength": 1},
    "titulo": {"type": "string", "minLength": 1},
    "subtitulo": {"type": "string"},
    "mensagem_central": {"type": "string", "minLength": 1},
    "notas_apresentador": {"type": "string", "minLength": 1},
    "fontes": {
        "type": "array",
        "items": {
            "type": "object",
            "required": ["arquivo", "localizador"],
            "properties": {
                "arquivo": {"type": "string", "minLength": 1},
                "localizador": {"type": "string", "minLength": 1}
            },
            "additionalProperties": False
        }
    },
    "conteudo": {
        "type": "object",
        "properties": {
            campo: {} for campo in campos_layout
        },
        "additionalProperties": False
    }
}

regras_layout = []

for item in layouts:

    campos = [
        campo for campo in item["campos_especificos"]
        if campo not in ("titulo", "subtitulo")
    ]

    regras_layout.append({
        "if": {
            "properties": {
                "layout": {"const": item["id"]}
            }
        },
        "then": {
            "properties": {
                "conteudo": {"required": campos}
            }
        }
    })

schema = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "Especificacao de apresentacao cientifica PICV",
    "type": "object",
    "required": ["fase", "titulo", "versao_design", "slides"],
    "additionalProperties": False,
    "properties": {
        "fase": {"type": "integer", "minimum": 1, "maximum": 12},
        "titulo": {"type": "string", "minLength": 1},
        "versao_design": {"const": VERSAO},
        "slides": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": [
                    "id", "layout", "secao", "titulo",
                    "mensagem_central", "notas_apresentador",
                    "fontes", "conteudo"
                ],
                "additionalProperties": False,
                "properties": propriedades_slide,
                "allOf": regras_layout
            }
        }
    }
}

# ==========================================================
# 5. MANUAL DE IDENTIDADE VISUAL
# ==========================================================

manual = """# Manual de identidade visual

## PICV CEPAGRI / UNICAMP

Versao: 1.0.0

Estado: proposta tecnica para aprovacao mediante demonstracao.

### 1. Objetivo

Manter uma identidade visual coerente em todas as 12 fases
do projeto, preservando a liberdade de composicao necessaria
a comunicacao de resultados cientificos distintos.

### 2. Referencia

Apresentacao da Fase 02, com 28 slides e proporcao 16:9.

A referencia foi submetida a auditoria estrutural,
tipografica e renderizacao pelo PowerPoint.

### 3. Identidade visual

- Fonte Aptos.
- Capa azul-petroleo com faixa lateral verde-petroleo.
- Slides internos com fundo branco-gelo.
- Faixa superior institucional.
- Titulos escuros e indicadores em verde-petroleo.
- Cartoes brancos com contornos discretos.
- Rodape com fonte cientifica e numero do slide.

### 4. Composicao

Utilizar alinhamentos consistentes, margens regulares,
espacamento adequado e hierarquia tipografica clara.

Evitar excesso de elementos, textos extensos e ornamentos
sem finalidade cientifica.

Nao reduzir fontes indiscriminadamente para encaixar
conteudo. Dividir o assunto quando necessario.

### 5. Graficos e tabelas

Preferir graficos nativos quando a edicao posterior for
util e a representacao cientifica puder ser preservada.

Utilizar figuras originais dos notebooks quando forem
necessarias para manter a fidelidade metodologica.

Nao distorcer imagens nem recortar eixos, legendas,
unidades ou informacoes relevantes.

### 6. Acessibilidade

Nao utilizar cor como unico mecanismo de classificacao.

Verificar contraste, legibilidade, tamanho das fontes
e descricao alternativa das figuras.

### 7. Controle de versao

O arquivo design_system.json constitui a especificacao
tecnica dos parametros visuais.

O catalogo_layouts.json identifica as composicoes
disponiveis.

Alteracoes devem ser documentadas e versionadas.

A referencia original permanece imutavel.
"""

manual += "\n### 8. Paleta cromatica\n\n"
manual += "| Funcao | Cor |\n|---|---|\n"

for nome, cor in design["paleta"].items():
    manual += f"| {nome} | {cor} |\n"

manual += "\n### 9. Tipografia\n\n"
manual += "| Elemento | Valor |\n|---|---|\n"

for nome, valor in design["tipografia"].items():
    manual += f"| {nome} | {valor} |\n"

manual += "\n### 10. Biblioteca de layouts\n\n"
manual += "| ID | Nome | Origem |\n|---|---|---|\n"

for item in layouts:
    manual += (
        f"| {item['id']} | {item['nome']} | "
        f"{item['origem']} |\n"
    )

manual += """
### 11. Limites da auditoria

A tipografia foi identificada nos paragrafos das caixas
de texto. Tabelas e graficos possuem estilos adicionais.

A inspecao assistida dos 28 slides em miniaturas permite
identificar composicoes, mas nao substitui revisao
individual em resolucao integral.

As geometrias e regras editoriais novas constituem
propostas, sujeitas a aprovacao estetica.
"""

# ==========================================================
# 6. PROTOCOLO DE COMUNICACAO CIENTIFICA
# ==========================================================

protocolo = """# Protocolo de comunicacao cientifica

## PICV CEPAGRI / UNICAMP

Versao: 1.0.0

Estado: proposta para aprovacao.

### 1. Principio fundamental

Automatizar a diagramacao, sem automatizar indiscriminadamente
a interpretacao cientifica.

Cada fase deve possuir planejamento editorial individualizado.

### 2. Estrutura narrativa

1. Contextualizacao do problema.
2. Objetivos da fase.
3. Materiais e fontes.
4. Metodologia e criterios.
5. Resultados.
6. Discussao cientifica.
7. Limitacoes e incertezas.
8. Validacao e reprodutibilidade.
9. Conclusoes.
10. Encaminhamentos.

A ordem pode ser adaptada a natureza da investigacao.

Nao existe quantidade fixa obrigatoria de slides.

### 3. Planejamento individual dos slides

Cada slide deve possuir:

- Identificador unico.
- Secao narrativa.
- Titulo informativo.
- Mensagem cientifica central.
- Layout adequado ao conteudo.
- Evidencias que sustentem a mensagem.
- Fonte rastreavel.
- Notas do apresentador.

A capa pode possuir apenas fontes institucionais
e notas introdutorias.

### 4. Integridade cientifica

Distinguir explicitamente:

- Observacao registrada.
- Evidencia documental.
- Resultado computacional.
- Interpretacao cientifica.
- Hipotese.
- Limitacao.
- Decisao metodologica.
- Conclusao validada.

Nao apresentar associacao temporal como causalidade.

Nao tratar concordancia documental como independencia
entre fontes.

Nao tratar comparacao instrumental como certificacao
metrologica absoluta.

Nao apresentar candidatos a recuperacao como valores
definitivamente incorporados.

### 5. Resultados quantitativos

Apresentar unidades, periodo, populacao ou amostra,
denominador e criterio de elegibilidade quando aplicaveis.

Diferenciar porcentagens de pontos percentuais.

Preservar a precisao original nos produtos cientificos.
Arredondar apenas para comunicacao visual.

Nao alterar dados para melhorar a aparencia dos graficos.

### 6. Rastreabilidade

Identificar os produtos cientificos que sustentam
cada resultado:

- Arquivo de origem.
- Notebook e celula.
- Tabela ou figura.
- Pagina do relatorio.
- Identificador documental.

Os localizadores devem corresponder a produtos reais.

### 7. Notas do apresentador

Incluir explicacao complementar da metodologia,
interpretacao, ressalvas e transicao narrativa.

As notas nao substituem informacoes indispensaveis
a compreensao do slide.

### 8. Escolha de representacao

Indicadores: resultados centrais.
Tabelas: comparacoes precisas.
Graficos: padroes e distribuicoes.
Linhas do tempo: eventos historicos.
Fluxogramas: procedimentos.
Equacoes: fundamentacao matematica.
Figuras: evidencias cientificas.
Paineis: discussao e limitacoes.

### 9. Validacao obrigatoria

Antes da aprovacao:

- Conferir todos os valores com as fontes.
- Conferir unidades e denominadores.
- Verificar referencias.
- Verificar coerencia narrativa.
- Verificar limites das caixas e sobreposicoes.
- Renderizar todos os slides.
- Inspecionar individualmente em resolucao adequada.
- Verificar eixos, legendas e tabelas.
- Conferir notas do apresentador.
- Registrar versao e SHA-256.

### 10. Preservacao

Nao sobrescrever apresentacoes anteriores sem
arquivamento e aprovacao.

Nao modificar notebooks, dados originais ou produtos
cientificos durante a diagramacao.

A aprovacao visual nao implica validacao meteorologica.
"""

# ==========================================================
# 7. EXPORTAR PRODUTOS
# ==========================================================

produtos = {
    "design_system.json": design,
    "catalogo_layouts.json": catalogo,
    "especificacao_apresentacao.schema.json": schema
}

for nome, dados in produtos.items():
    salvar_json(BASE / nome, dados)
    print("Exportado:", nome)

(BASE / "Manual_Identidade_Visual.md").write_text(
    manual, encoding="utf-8"
)

(BASE / "Protocolo_Comunicacao_Cientifica.md").write_text(
    protocolo, encoding="utf-8"
)

nomes = list(produtos) + [
    "Manual_Identidade_Visual.md",
    "Protocolo_Comunicacao_Cientifica.md"
]

# ==========================================================
# 8. VALIDACAO ESTRUTURAL
# ==========================================================

print("\n=== VALIDACAO DA PADRONIZACAO ===")

ids = [item["id"] for item in layouts]

testes = {
    "referencia_preservada": sha256(REF) == hash_antes,
    "original_preservado": sha256(ORIGINAL) == hash_antes,
    "quantidade_layouts": len(layouts) == 12,
    "identificadores_unicos": len(ids) == len(set(ids)),
    "layouts_referencia": sum(
        x["origem"] == "REFERENCIA" for x in layouts
    ) == 7,
    "layouts_propostos": sum(
        x["origem"] == "PROPOSTO" for x in layouts
    ) == 5,
    "cobertura_slides_referencia": sorted(
        n for x in layouts for n in x["slides_referencia"]
    ) == list(range(1, 29)),
    "tipografia_aptos": design["tipografia"]["familia"] == "Aptos",
    "proporcao_16_9": abs(
        prs.slide_width / prs.slide_height - 16 / 9
    ) < 0.001,
    "schema_layouts_coerentes": (
        schema["properties"]["slides"]["items"]
        ["properties"]["layout"]["enum"] == ids
    ),
    "produtos_presentes": all(
        (BASE / nome).is_file()
        and (BASE / nome).stat().st_size > 0
        for nome in nomes
    ),
    "jsons_legiveis": all(
        ler_json(BASE / nome) == dados
        for nome, dados in produtos.items()
    )
}

for nome, resultado in testes.items():
    print(f"{nome}: {'OK' if resultado else 'FALHA'}")

exigir(all(testes.values()), "Falha na validacao.")

# ==========================================================
# 9. MANIFESTO
# ==========================================================

manifesto = {
    "id": "PICV-PADRONIZACAO-001",
    "versao": VERSAO,
    "status": "CONSOLIDACAO_TECNICA_CONCLUIDA",
    "aprovacao_estetica_definitiva": False,
    "motor_geracao_implementado": False,
    "schema_validado_por_biblioteca_externa": False,
    "referencia_sha256": hash_antes,
    "python_pptx": version("python-pptx"),
    "testes": testes,
    "testes_aprovados": sum(testes.values()),
    "total_testes": len(testes),
    "produtos": [
        {
            "arquivo": nome,
            "bytes": (BASE / nome).stat().st_size,
            "sha256": sha256(BASE / nome)
        }
        for nome in nomes
    ],
    "script_sha256": sha256(Path(__file__)),
    "data_utc": datetime.now(timezone.utc).isoformat()
}

salvar_json(BASE / "manifesto_padronizacao.json", manifesto)

nomes.append("manifesto_padronizacao.json")

# ==========================================================
# 10. COMPACTACAO
# ==========================================================

zip_path = BASE / "Padronizacao_Apresentacoes_PICV_v1.0.0.zip"

with zipfile.ZipFile(
    zip_path, "w", compression=zipfile.ZIP_DEFLATED
) as pacote:

    for nome in nomes:
        pacote.write(BASE / nome, arcname=nome)

    pacote.write(
        Path(__file__),
        arcname="scripts/consolidar_padrao.py"
    )

with zipfile.ZipFile(zip_path) as pacote:

    exigir(pacote.testzip() is None, "ZIP corrompido.")

    for produto in manifesto["produtos"]:

        dados = pacote.read(produto["arquivo"])

        exigir(
            hashlib.sha256(dados).hexdigest().upper()
            == produto["sha256"],
            "Divergencia no ZIP."
        )

print("\n" + "=" * 60)
print("ETAPAS 04, 05 E 06 - CONSOLIDACAO TECNICA")
print("=" * 60)
print(f"Testes aprovados: {sum(testes.values())}/{len(testes)}")
print("Layouts identificados na referencia: 7")
print("Layouts complementares propostos: 5")
print("Total de layouts especificados: 12")
print(f"Produtos de padronizacao: {len(nomes)}")
print("Referencia original: PRESERVADA")
print("Motor de geracao: PENDENTE")
print("Aprovacao estetica definitiva: PENDENTE")
print("ZIP:", zip_path)
print("SHA-256 ZIP:", sha256(zip_path))
