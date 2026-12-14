"""Verifica que no existan secretos hardcodeados y que .env esté ignorado."""

from __future__ import annotations

from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_BLOQUE = Path(__file__).resolve().parent

PATRONES_SECRETOS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Google Gemini API Key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("OpenAI API Key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("Clave privada PEM", re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)

EXTENSIONES_EXCLUIDAS = {
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".pyc", ".db", ".sqlite", ".jsonl",
}
CARPETAS_EXCLUIDAS = {".venv", "venv", "__pycache__", ".git", "chroma_db", "logs", "data"}


def es_archivo_revisable(ruta: Path) -> bool:
    if any(parte in CARPETAS_EXCLUIDAS for parte in ruta.parts):
        return False
    if ruta.name == ".env":
        return False
    return ruta.suffix.lower() not in EXTENSIONES_EXCLUIDAS


def main() -> int:
    hallazgos: list[str] = []

    gitignore = RAIZ / ".gitignore"
    if not gitignore.exists():
        hallazgos.append("Falta .gitignore en la raíz del repositorio.")
    else:
        contenido_gi = gitignore.read_text(encoding="utf-8", errors="replace")
        if ".env" not in contenido_gi:
            hallazgos.append(".gitignore no excluye '.env'.")

    if (RAIZ / ".env").exists():
        print("AVISO: existe '.env' en local (asegúrate de que no esté versionado en Git).")

    for archivo in sorted(RAIZ.rglob("*")):
        if not archivo.is_file() or not es_archivo_revisable(archivo):
            continue
        texto = archivo.read_text(encoding="utf-8", errors="replace")
        for nombre, patron in PATRONES_SECRETOS:
            if patron.search(texto):
                rel = archivo.relative_to(RAIZ)
                hallazgos.append(f"Posible secreto ({nombre}) en {rel}")

    if hallazgos:
        for h in hallazgos:
            print("ERROR:", h)
        return 1

    print("buscar_secretos: sin secretos expuestos y .env protegido en .gitignore")
    return 0


if __name__ == "__main__":
    sys.exit(main())