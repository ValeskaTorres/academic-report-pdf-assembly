"""Confere os PDFs montados: páginas, tamanho, marcadores, avisos pendentes e miniaturas.

Uso:
    python src/check.py output/relatorio_completo.pdf [outros.pdf ...]
"""
import shutil
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader


def outline_titles(reader, items=None, depth=0):
    items = reader.outline if items is None else items
    for it in items:
        if isinstance(it, list):
            yield from outline_titles(reader, it, depth + 1)
        else:
            yield depth, it.title, reader.get_destination_page_number(it) + 1


def check(path: Path) -> None:
    reader = PdfReader(path)
    print(f"\n== {path.name}: {len(reader.pages)} páginas, {path.stat().st_size / 1_048_576:.1f} MB")
    print("Marcadores:")
    for depth, title, page in outline_titles(reader):
        print(f"  {'  ' * depth}{title} (p. {page})")

    pending = [i + 1 for i, pg in enumerate(reader.pages) if "A INCLUIR" in (pg.extract_text() or "")]
    print("Páginas 'A INCLUIR':", pending or "nenhuma")

    # Miniaturas para conferência visual rápida (precisa do poppler-utils).
    if shutil.which("pdftoppm"):
        thumbs = path.parent / f"thumbs_{path.stem}"
        thumbs.mkdir(exist_ok=True)
        subprocess.run(["pdftoppm", "-png", "-scale-to", "200", str(path), str(thumbs / "p")], check=True)
        print(f"Miniaturas em {thumbs}/")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        check(Path(arg))
