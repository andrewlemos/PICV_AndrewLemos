from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]

CONFIG = json.loads(
    (ROOT / "config" / "project_paths.json")
    .read_text(encoding="utf-8")
)


def caminho(nome, criar=False):

    caminhos = {
        **CONFIG["caminhos_relativos"],
        **CONFIG["caminhos_externos"]
    }

    if nome not in caminhos:
        raise KeyError(f"Caminho desconhecido: {nome}")

    destino = (ROOT / caminhos[nome]).resolve()

    if criar:
        destino.mkdir(parents=True, exist_ok=True)

    return destino


def relatorio(fase):

    return caminho("relatorios", criar=True) / (
        f"Relatorio_Fase_{int(fase):02d}_PICV.pdf"
    )


def apresentacao(fase):

    return caminho("apresentacoes", criar=True) / (
        f"Apresentacao_Fase_{int(fase):02d}_PICV.pptx"
    )


def exportacao(fase, nome):

    if Path(nome).name != nome:
        raise ValueError("Informe apenas o nome do arquivo.")

    pasta = caminho("exportacoes") / f"fase{int(fase):02d}"

    pasta.mkdir(parents=True, exist_ok=True)

    return pasta / nome


def identificador(fase, produto):

    return f"F{int(fase):02d}-{int(produto):03d}"
