#!/usr/bin/env python3
import base64
import io
from flask import Flask, render_template, request, send_file, jsonify

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB

DOCX_MAGIC = b"PK\x03\x04"


def decode_base64(raw: str) -> bytes:
    raw = raw.strip().replace("\n", "").replace("\r", "").replace(" ", "")
    padding = 4 - len(raw) % 4
    if padding != 4:
        raw += "=" * padding
    return base64.b64decode(raw)


def convert_to_docx_bytes(data: bytes) -> tuple[bytes, str]:
    """Returns (docx_bytes, detected_mode)."""
    if data[:4] == DOCX_MAGIC:
        return data, "docx"

    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return data, "binary"

    from docx import Document
    from docx.shared import Pt

    doc = Document()
    doc.add_heading("Contenido decodificado de Base64", level=1)
    for line in text.splitlines():
        para = doc.add_paragraph(line)
        para.style.font.size = Pt(11)

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read(), "text"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/convert", methods=["POST"])
def convert():
    body = request.get_json(silent=True) or {}
    raw = body.get("base64", "").strip()

    if not raw:
        return jsonify({"error": "No se recibió ninguna cadena base64."}), 400

    try:
        data = decode_base64(raw)
    except Exception as exc:
        return jsonify({"error": f"Base64 inválido: {exc}"}), 400

    try:
        docx_bytes, mode = convert_to_docx_bytes(data)
    except Exception as exc:
        return jsonify({"error": f"Error al generar el documento: {exc}"}), 500

    return send_file(
        io.BytesIO(docx_bytes),
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        as_attachment=True,
        download_name="convertido.docx",
    )


if __name__ == "__main__":
    app.run(debug=True, port=8080)
