#!/usr/bin/env python3
"""
Base64 to Word Converter

Converts a base64-encoded string into a .docx Word document.

Modes:
  - If the base64 string encodes a binary .docx file, it writes it directly.
  - If the base64 string encodes plain text, it wraps the content in a new .docx.

Usage:
  python3 base64_to_word.py <base64_string_or_file> [output.docx]
  python3 base64_to_word.py --file input.txt output.docx
  echo "<base64>" | python3 base64_to_word.py - output.docx
"""

import argparse
import base64
import sys
from pathlib import Path

DOCX_MAGIC = b"PK\x03\x04"  # ZIP/DOCX magic bytes


def decode_base64(raw: str) -> bytes:
    raw = raw.strip().replace("\n", "").replace("\r", "").replace(" ", "")
    # Add padding if missing
    padding = 4 - len(raw) % 4
    if padding != 4:
        raw += "=" * padding
    try:
        return base64.b64decode(raw)
    except Exception as exc:
        sys.exit(f"Error: la cadena base64 no es válida — {exc}")


def write_as_docx(data: bytes, output_path: Path) -> None:
    output_path.write_bytes(data)


def wrap_text_in_docx(text: str, output_path: Path) -> None:
    from docx import Document
    from docx.shared import Pt

    doc = Document()
    doc.add_heading("Contenido decodificado de Base64", level=1)
    for line in text.splitlines():
        para = doc.add_paragraph(line)
        para.style.font.size = Pt(11)
    doc.save(str(output_path))


def convert(base64_input: str, output_path: Path) -> None:
    data = decode_base64(base64_input)

    if data[:4] == DOCX_MAGIC:
        print("Detectado: archivo .docx binario — escribiendo directamente.")
        write_as_docx(data, output_path)
    else:
        try:
            text = data.decode("utf-8")
            print("Detectado: texto plano — creando documento Word.")
            wrap_text_in_docx(text, output_path)
        except UnicodeDecodeError:
            # Unknown binary — save raw and warn
            print(
                "Advertencia: el contenido no es texto UTF-8 ni .docx reconocido.\n"
                "Guardando los bytes decodificados tal cual.",
                file=sys.stderr,
            )
            write_as_docx(data, output_path)

    print(f"Archivo guardado en: {output_path.resolve()}")


def read_input(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    path = Path(source)
    if path.exists():
        return path.read_text(encoding="utf-8")
    # Treat as a raw base64 string
    return source


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convierte una cadena base64 a un archivo Word (.docx).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "input",
        help=(
            "Cadena base64, ruta a un archivo .txt con base64, "
            "o '-' para leer de stdin."
        ),
    )
    parser.add_argument(
        "output",
        nargs="?",
        default="output.docx",
        help="Ruta del archivo Word de salida (por defecto: output.docx).",
    )
    args = parser.parse_args()

    base64_input = read_input(args.input)
    output_path = Path(args.output)
    if output_path.suffix.lower() != ".docx":
        output_path = output_path.with_suffix(".docx")

    convert(base64_input, output_path)


if __name__ == "__main__":
    main()
