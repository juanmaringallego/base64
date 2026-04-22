# Base64 to Word Converter

Convierte una cadena base64 en un archivo Word (`.docx`).

Soporta dos modos automáticamente:

- **Texto plano**: si el base64 codifica texto UTF-8, se crea un documento Word con ese contenido.
- **Archivo .docx binario**: si el base64 codifica un `.docx`, se escribe directamente al disco.

## Requisitos

```bash
pip install -r requirements.txt
```

## Uso

```bash
# Pasar la cadena base64 directamente
python3 base64_to_word.py <cadena_base64> [salida.docx]

# Leer el base64 desde un archivo de texto
python3 base64_to_word.py mi_archivo.txt salida.docx

# Leer desde stdin
echo "<cadena_base64>" | python3 base64_to_word.py - salida.docx
```

El archivo de salida por defecto es `output.docx` si no se especifica.

## Ejemplos

```bash
# Texto codificado en base64
python3 base64_to_word.py SG9sYSBNdW5kbw== hola.docx

# Archivo Word codificado en base64
base64 documento.docx | python3 base64_to_word.py - recuperado.docx
```
