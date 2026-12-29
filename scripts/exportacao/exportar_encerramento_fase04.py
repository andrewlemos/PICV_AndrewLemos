import csv
import hashlib
import json
import os
import zipfile
import re

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DIR = ROOT / "metadata" / "data_standardization"

MANIFESTO = (
    DIR / "237_manifesto_encerramento_fase04.csv"
)

SINTESE = (
    DIR / "236_sintese_encerramento_fase04.json"
)

ZIP = (
    ROOT.parent / "Exportacoes_Auditoria"
    / "fase04"
    / "Fase04_Encerramento_Final.zip"
)
ZIP.parent.mkdir(parents=True, exist_ok=True)

TEMP = ZIP.with_suffix(".zip.part")


def exigir(condicao, mensagem):

    if not condicao:
        raise RuntimeError(mensagem)


def hash_stream(stream):

    h = hashlib.sha256()

    for bloco in iter(
        lambda: stream.read(1024 * 1024),
        b""
    ):
        h.update(bloco)

    return h.hexdigest().upper()


def hash_file(caminho):

    with caminho.open("rb") as arquivo:
        return hash_stream(arquivo)


# 1. Verificacao da sintese

with SINTESE.open(encoding="utf-8") as arquivo:
    sintese = json.load(arquivo)

esperados = {

    "status":
        "CONCLUIDA_COM_PENDENCIAS_CIENTIFICAS",

    "versao_consolidacao": "1.1.1",

    "registros_fisicos": 1828182,

    "macroetapas_concluidas": 15,

    "progresso_computacional_pct": 100.0,

    "registros_descartados": 0,

    "registros_fundidos": 0,

    "registros_corrigidos": 0,

    "contrato_fase05_validado": True,

    "fase04_encerrada": True
}

for campo, esperado in esperados.items():

    exigir(
        sintese.get(campo) == esperado,
        f"Sintese divergente: {campo}"
    )

exigir(
    sintese["criterios_encerramento_aprovados"]
    == sintese["criterios_encerramento_total"]
    == 20,
    "Criterios de encerramento incompletos."
)

# 2. Verificacao do manifesto

with MANIFESTO.open(
    encoding="utf-8-sig",
    newline=""
) as arquivo:

    itens = list(csv.DictReader(arquivo))

exigir(
    len(itens) == 21,
    "Quantidade incorreta de produtos."
)

exigir(
    len({i["Arquivo"] for i in itens}) == 21,
    "Nomes duplicados."
)

numeracao = {

    int(i["Arquivo"].split("_", 1)[0])

    for i in itens

    if re.match(r"^\d{3}_", i["Arquivo"])
}

exigir(
    numeracao == set(range(224, 237)),
    "Numeracao incompleta."
)

for extensao in [".png", ".pdf"]:

    exigir(
        sum(
            i["Arquivo"].endswith(extensao)
            for i in itens
        ) == 4,
        f"Quantidade incorreta de figuras {extensao}"
    )

# 3. Verificacao dos produtos originais

for item in itens:

    caminho = (
        ROOT / item["Caminho_Relativo"]
    ).resolve()

    exigir(
        caminho.is_relative_to(ROOT),
        "Caminho fora do projeto."
    )

    exigir(
        caminho.is_file(),
        f"Arquivo ausente: {caminho}"
    )

    exigir(
        caminho.name == item["Arquivo"],
        "Nome de arquivo divergente."
    )

    exigir(
        caminho.stat().st_size
        == int(item["Tamanho_Bytes"]),
        f"Tamanho divergente: {caminho.name}"
    )

    exigir(
        hash_file(caminho)
        == item["SHA256"].upper(),
        f"SHA256 divergente: {caminho.name}"
    )

    print(f"[OK] {caminho.name}")

# 4. Verificacao das entradas da Fase 05

with (
    DIR / "233_contrato_entrada_fase05.json"
).open(encoding="utf-8") as arquivo:

    contrato = json.load(arquivo)

for serie, entrada in contrato["entradas"].items():

    caminho = (
        ROOT / entrada["caminho_relativo"]
    ).resolve()

    exigir(
        caminho.is_relative_to(ROOT)
        and caminho.is_file(),
        f"Entrada ausente: {serie}"
    )

    exigir(
        hash_file(caminho) == entrada["sha256"],
        f"Entrada da Fase 05 alterada: {serie}"
    )

    print(f"[ENTRADA QC OK] Serie {serie}")

# 5. Criacao e auditoria do ZIP

try:

    with zipfile.ZipFile(
        TEMP,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6,
        allowZip64=True
    ) as z:

        for item in itens:

            z.write(
                ROOT / item["Caminho_Relativo"],
                arcname=item["Arquivo"]
            )

        z.write(
            MANIFESTO,
            arcname=MANIFESTO.name
        )

    with zipfile.ZipFile(TEMP, "r") as z:

        exigir(
            len(z.namelist()) == 22,
            "Quantidade incorreta de entradas."
        )

        exigir(
            len(set(z.namelist())) == 22,
            "Entradas duplicadas."
        )

        exigir(
            z.testzip() is None,
            "Falha CRC."
        )

        for item in itens:

            nome = item["Arquivo"]

            exigir(
                z.getinfo(nome).file_size
                == int(item["Tamanho_Bytes"]),
                f"Tamanho interno divergente: {nome}"
            )

            with z.open(nome) as stream:
                observado = hash_stream(stream)

            exigir(
                observado == item["SHA256"].upper(),
                f"Hash interno divergente: {nome}"
            )

            print(f"[ZIP OK] {nome}")

        with z.open(MANIFESTO.name) as stream:

            exigir(
                hash_stream(stream)
                == hash_file(MANIFESTO),
                "Manifesto interno divergente."
            )

    os.replace(TEMP, ZIP)

finally:

    if TEMP.exists():
        TEMP.unlink()

print("\n" + "=" * 65)
print("PACOTE DE ENCERRAMENTO DA FASE 04 VALIDADO")
print("=" * 65)

print("Produtos verificados: 21/21")
print("Arquivos no ZIP: 22")
print("Criterios de encerramento: 20/20")
print("Integridade CRC: APROVADA")
print("SHA256:", hash_file(ZIP))

print(
    "Tamanho:",
    f"{ZIP.stat().st_size / 1024**2:.2f} MiB"
)

print("\nArquivo gerado:")
print(ZIP)
