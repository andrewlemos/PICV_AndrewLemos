import csv
import hashlib
import json
import os
import zipfile

from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]

DIR = ROOT / "metadata" / "data_standardization"

MANIFESTO = (
    DIR / "223_manifesto_consolidacao_estrutural.csv"
)

SINTESE = (
    DIR / "222_sintese_consolidacao_estrutural.json"
)

ZIP = (
    ROOT.parent / "Exportacoes_Auditoria"
    / "fase04"
    / "Fase04_Consolidacao_Estrutural_v111.zip"
)
ZIP.parent.mkdir(parents=True, exist_ok=True)

TEMP = ZIP.with_suffix(".zip.part")


def exigir(condicao, mensagem):

    if not condicao:

        raise RuntimeError(mensagem)


def sha256_stream(stream):

    h = hashlib.sha256()

    while True:

        bloco = stream.read(1024 * 1024)

        if not bloco:
            break

        h.update(bloco)

    return h.hexdigest().upper()


def sha256_file(path):

    with path.open("rb") as arquivo:

        return sha256_stream(arquivo)


# ------------------------------------------------------------
# 1. Validacao da sintese
# ------------------------------------------------------------

with SINTESE.open(encoding="utf-8") as arquivo:

    sintese = json.load(arquivo)

esperados = {

    "versao": "1.1.1",

    "status": "CONSOLIDACAO_ESTRUTURAL_VALIDADA",

    "registros_fisicos": 1828182,

    "registros_auditados": 1828182,

    "flags_true": 8119,

    "flags_false": 1183062,

    "flags_nulas": 637001,

    "divergencias": 0,

    "registros_descartados": 0,

    "registros_fundidos": 0,

    "registros_corrigidos": 0,

    "fase04_encerrada": False
}

for campo, esperado in esperados.items():

    exigir(

        sintese.get(campo) == esperado,

        f"Sintese divergente: {campo}"
    )

# ------------------------------------------------------------
# 2. Validacao do manifesto
# ------------------------------------------------------------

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

    len({item["Arquivo"] for item in itens}) == 21,

    "Nomes duplicados."
)

parquets_esperados = {

    f"CONSOLIDADO_serie{s}_estrutural_v111.parquet": n

    for s, n in {

        "111": 1801657,

        "222": 13196,

        "265": 13329
    }.items()
}

parquets_encontrados = {

    item["Arquivo"]

    for item in itens

    if item["Arquivo"].endswith(".parquet")
}

exigir(

    parquets_encontrados == set(parquets_esperados),

    "Parquets consolidados divergentes."
)

numeracao = {

    int(item["Arquivo"].split("_", 1)[0])

    for item in itens

    if not item["Arquivo"].endswith(".parquet")
}

exigir(

    numeracao == set(range(205, 223)),

    "Numeracao dos produtos divergente."
)

# ------------------------------------------------------------
# 3. Validacao dos arquivos originais
# ------------------------------------------------------------

print("\nVALIDANDO PRODUTOS ORIGINAIS\n")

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

        sha256_file(caminho)

        == item["SHA256"].upper(),

        f"SHA256 divergente: {caminho.name}"
    )

    if caminho.name in parquets_esperados:

        with pq.ParquetFile(caminho) as parquet:

            exigir(

                parquet.metadata.num_rows

                == parquets_esperados[caminho.name],

                f"Contagem divergente: {caminho.name}"
            )

            exigir(

                parquet.schema_arrow.metadata.get(b"versao")

                == b"1.1.1",

                f"Versao divergente: {caminho.name}"
            )

    print(f"[OK] {caminho.name}")

# ------------------------------------------------------------
# 4. Criacao do ZIP
# ------------------------------------------------------------

try:

    with zipfile.ZipFile(

        TEMP,

        mode="w",

        compression=zipfile.ZIP_DEFLATED,

        compresslevel=6,

        allowZip64=True

    ) as z:

        for item in itens:

            caminho = ROOT / item["Caminho_Relativo"]

            z.write(

                caminho,

                arcname=item["Arquivo"]
            )

        z.write(

            MANIFESTO,

            arcname=MANIFESTO.name
        )

    # --------------------------------------------------------
    # 5. Auditoria interna do ZIP
    # --------------------------------------------------------

    print("\nVALIDANDO CONTEUDO INTERNO\n")

    with zipfile.ZipFile(TEMP, "r") as z:

        exigir(

            len(z.namelist()) == 22,

            "Quantidade incorreta de arquivos."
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

                h = sha256_stream(stream)

            exigir(

                h == item["SHA256"].upper(),

                f"Hash interno divergente: {nome}"
            )

            print(f"[ZIP OK] {nome}")

        with z.open(MANIFESTO.name) as stream:

            exigir(

                sha256_stream(stream)

                == sha256_file(MANIFESTO),

                "Manifesto interno divergente."
            )

    os.replace(TEMP, ZIP)

finally:

    if TEMP.exists():

        TEMP.unlink()

# ------------------------------------------------------------
# 6. Resultado final
# ------------------------------------------------------------

print("\n" + "=" * 65)

print("PACOTE DE CONSOLIDACAO V1.1.1 VALIDADO")

print("=" * 65)

print("Produtos verificados: 21/21")

print("Arquivos no ZIP: 22")

print("Integridade CRC: APROVADA")

print("Registros fisicos: 1.828.182")

print("Registros auditados: 1.828.182")

print("Flags True: 8.119")

print("Flags False: 1.183.062")

print("Flags nulas: 637.001")

print("Divergencias: 0")

print(

    "Tamanho do ZIP:",

    f"{ZIP.stat().st_size / 1024**2:.2f} MiB"
)

print("SHA256:", sha256_file(ZIP))

print("\nArquivo gerado:")

print(ZIP)
