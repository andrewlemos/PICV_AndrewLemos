import csv
import hashlib
import json
import os
import zipfile

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DIR = ROOT / "metadata" / "quality_control"

MANIFESTO = DIR / "252_manifesto_inicializacao_fase05.csv"

SINTESE = DIR / "251_sintese_inicializacao_fase05.json"

ZIP = (
    ROOT.parent / "Exportacoes_Auditoria"
    / "fase05"
    / "Fase05_Inicializacao.zip"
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


with SINTESE.open(
    encoding="utf-8-sig"
) as arquivo:

    sintese = json.load(arquivo)


esperados = {

    "status": "INICIALIZACAO_VALIDADA",

    "registros_entrada": 1828182,

    "bases_entrada": 9,

    "series_entrada": 3,

    "pendencias_cientificas": 16,

    "limitacoes_documentadas": 11,

    "criterios_aprovados": 15,

    "criterios_total": 15,

    "entradas_preservadas": True,

    "regras_qc_validadas": 0,

    "valores_corrigidos": 0,

    "fase05_concluida": False
}

for campo, esperado in esperados.items():

    exigir(
        sintese.get(campo) == esperado,
        f"Sintese divergente: {campo}"
    )


with MANIFESTO.open(
    encoding="utf-8-sig",
    newline=""
) as arquivo:

    itens = list(csv.DictReader(arquivo))


exigir(
    len(itens) == 14,
    "Quantidade incorreta de produtos."
)

exigir(
    len({i["Arquivo"] for i in itens}) == 14,
    "Nomes duplicados."
)

numeracao = {

    int(i["Arquivo"].split("_", 1)[0])

    for i in itens
}

exigir(
    numeracao == set(range(238, 252)),
    "Numeracao incompleta."
)


for item in itens:

    caminho = (
        ROOT / item["Caminho_Relativo"]
    ).resolve()

    exigir(
        caminho.is_relative_to(ROOT)
        and caminho.is_file(),
        f"Arquivo invalido: {caminho}"
    )

    exigir(
        caminho.name == item["Arquivo"],
        "Nome divergente."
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


try:

    with zipfile.ZipFile(
        TEMP,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6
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
            len(z.namelist()) == 15,
            "Quantidade incorreta de arquivos."
        )

        exigir(
            len(set(z.namelist())) == 15,
            "Arquivos duplicados."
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
print("FASE 05 - PACOTE DE INICIALIZACAO VALIDADO")
print("=" * 65)

print("Produtos manifestados: 14/14")
print("Arquivos no ZIP: 15")
print("Criterios aprovados: 15/15")
print("Integridade CRC: APROVADA")
print("SHA256:", hash_file(ZIP))
print("Arquivo:", ZIP)
