from __future__ import annotations

import argparse
import unicodedata
from pathlib import Path
import xml.etree.ElementTree as ET


def remover_acentos(texto: str) -> str:
    """Remove acentos e caracteres diacríticos (incluindo ç -> c)."""
    normalizado = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in normalizado if not unicodedata.combining(c))


def ler_texto_com_fallback(caminho: Path) -> str:
    """Lê arquivo tentando UTF-8 primeiro e depois Latin-1/CP1252."""
    bruto = caminho.read_bytes()

    for encoding in ("utf-8", "cp1252", "latin-1"):
        try:
            return bruto.decode(encoding)
        except UnicodeDecodeError:
            continue

    # Fallback final preservando ao máximo o conteúdo
    return bruto.decode("utf-8", errors="replace")


def converter_mca_para_xml_organizado(entrada: Path, saida: Path) -> None:
    texto = ler_texto_com_fallback(entrada)
    texto_sem_acentos = remover_acentos(texto)

    try:
        raiz = ET.fromstring(texto_sem_acentos)
    except ET.ParseError as exc:
        raise ValueError(
            "Nao foi possivel interpretar o XML apos remover acentos. "
            "Verifique se o arquivo contem caracteres especiais nao escapados "
            "(por exemplo '&' sem '&amp;')."
        ) from exc

    arvore = ET.ElementTree(raiz)
    ET.indent(arvore, space="  ")
    arvore.write(saida, encoding="utf-8", xml_declaration=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Le um arquivo .mca (XML sem identacao), remove acentos/cedilha "
            "e salva um XML identado para abrir no Excel."
        )
    )
    parser.add_argument(
        "entrada",
        nargs="?",
        type=Path,
        help="Caminho do arquivo .mca de entrada (opcional se houver apenas 1 .mca na pasta)",
    )
    parser.add_argument(
        "-o",
        "--saida",
        type=Path,
        help="Caminho do arquivo XML de saida (padrao: mesmo nome com extensao .xml)",
    )

    args = parser.parse_args()

    if args.entrada is not None:
        entrada = args.entrada
    else:
        candidatos = sorted(Path.cwd().glob("*.mca")) + sorted(Path.cwd().glob("*.MCA"))
        if len(candidatos) == 1:
            entrada = candidatos[0]
            print(f"Entrada detectada automaticamente: {entrada}")
        elif len(candidatos) == 0:
            raise FileNotFoundError("Nenhum arquivo .mca encontrado na pasta atual. Informe o caminho de entrada.")
        else:
            raise ValueError("Ha mais de um arquivo .mca na pasta atual. Informe qual usar no argumento de entrada.")

    if not entrada.exists():
        raise FileNotFoundError(f"Arquivo de entrada nao encontrado: {entrada}")

    saida = args.saida if args.saida else entrada.with_suffix(".xml")
    converter_mca_para_xml_organizado(entrada, saida)

    print(f"Arquivo convertido com sucesso: {saida}")


if __name__ == "__main__":
    main()