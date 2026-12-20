"""Monta relatório + anexos em um único PDF, com separadores, marcadores e compressão.

Gera duas versões:
- completa: todos os anexos;
- leve: anexos marcados como `heavy` viram uma página-aviso.

Uso:
    python src/assemble.py --config annexes.yaml --out-dir output
"""
from __future__ import annotations

import argparse
import io
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

W, H = A4
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
OFFICE_EXT = {".pptx", ".ppt", ".docx", ".doc", ".odp", ".odt"}


@dataclass
class Annex:
    letter: str
    title: str
    files: list[Path]
    heavy: bool = False
    missing: list[Path] = field(default_factory=list)


# ---------- páginas geradas ----------

def _one_page(draw) -> PdfReader:
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    draw(c)
    c.showPage()
    c.save()
    buf.seek(0)
    return PdfReader(buf)


def divider_page(annex: Annex) -> PdfReader:
    """Folha de abertura do anexo, no padrão ABNT: 'ANEXO A – TÍTULO'."""
    def draw(c):
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(W / 2, H / 2 + 0.5 * cm, f"ANEXO {annex.letter}")
        c.setFont("Helvetica", 13)
        c.drawCentredString(W / 2, H / 2 - 0.7 * cm, annex.title.upper())
    return _one_page(draw)


def notice_page(text: str, detail: str) -> PdfReader:
    """Página-aviso: deixa claro o que falta sem travar a entrega."""
    def draw(c):
        c.setStrokeColorRGB(0.6, 0, 0)
        c.setLineWidth(2)
        c.rect(3 * cm, H / 2 - 3 * cm, W - 6 * cm, 6 * cm)
        c.setFont("Helvetica-Bold", 18)
        c.setFillColorRGB(0.6, 0, 0)
        c.drawCentredString(W / 2, H / 2 + 0.8 * cm, text)
        c.setFont("Helvetica", 11)
        c.setFillColorRGB(0, 0, 0)
        c.drawCentredString(W / 2, H / 2 - 0.8 * cm, detail)
    return _one_page(draw)


# ---------- conversões ----------

def image_page(path: Path, max_px: int, quality: int) -> PdfReader:
    """Reduz a imagem, salva como JPEG e centraliza numa página A4 com margem de 2 cm."""
    img = Image.open(path)
    img = img.convert("RGB")
    img.thumbnail((max_px, max_px))
    jpg = io.BytesIO()
    img.save(jpg, "JPEG", quality=quality, optimize=True)
    jpg.seek(0)

    def draw(c):
        box_w, box_h = W - 4 * cm, H - 4 * cm
        scale = min(box_w / img.width, box_h / img.height)
        w, h = img.width * scale, img.height * scale
        c.drawImage(ImageReader(jpg), (W - w) / 2, (H - h) / 2, w, h)
    return _one_page(draw)


def office_to_pdf(path: Path, tmp: Path) -> PdfReader:
    """Converte .pptx/.docx com o LibreOffice em modo headless."""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError(f"LibreOffice não encontrado para converter {path.name}")
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(tmp), str(path)],
                   check=True, capture_output=True)
    return PdfReader(tmp / (path.stem + ".pdf"))


def file_to_pdf(path: Path, tmp: Path, max_px: int, quality: int) -> PdfReader:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return PdfReader(path)
    if ext in IMAGE_EXT:
        return image_page(path, max_px, quality)
    if ext in OFFICE_EXT:
        return office_to_pdf(path, tmp)
    raise ValueError(f"Formato não suportado: {path}")


# ---------- montagem ----------

def load_config(config_path: Path) -> tuple[Path, list[Annex]]:
    base = config_path.parent
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    annexes = []
    for a in cfg["annexes"]:
        files = [base / f for f in a["files"]]
        annexes.append(Annex(a["letter"], a["title"], [f for f in files if f.exists()],
                             a.get("heavy", False), [f for f in files if not f.exists()]))
    return base / cfg["report"], annexes


def build(report: Path, annexes: list[Annex], out: Path, light: bool,
          max_px: int, quality: int) -> int:
    writer = PdfWriter()
    with tempfile.TemporaryDirectory() as tmp_name:
        tmp = Path(tmp_name)
        writer.append(PdfReader(report))
        writer.add_outline_item("Relatório", 0)
        annex_root = None

        for annex in annexes:
            start = len(writer.pages)
            writer.append(divider_page(annex))
            if annex_root is None:  # o marcador só pode apontar para uma página que já existe
                annex_root = writer.add_outline_item("Anexos", start)
            if light and annex.heavy:
                writer.append(notice_page("DISPONÍVEL NA VERSÃO COMPLETA",
                                          f"Anexo {annex.letter} omitido para reduzir o tamanho."))
            else:
                for f in annex.files:
                    writer.append(file_to_pdf(f, tmp, max_px, quality))
                for f in annex.missing:
                    writer.append(notice_page("A INCLUIR", f"Arquivo pendente: {f.name}"))
            writer.add_outline_item(f"Anexo {annex.letter} – {annex.title}", start, parent=annex_root)

        writer.compress_identical_objects()  # remove objetos repetidos e órfãos
        writer.page_mode = "/UseOutlines"  # abre com o painel de marcadores visível
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "wb") as fh:
            writer.write(fh)
    return len(writer.pages)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--config", type=Path, default=Path("annexes.yaml"))
    p.add_argument("--out-dir", type=Path, default=Path("output"))
    p.add_argument("--max-px", type=int, default=1600, help="lado maior das imagens, em pixels")
    p.add_argument("--quality", type=int, default=70, help="qualidade JPEG (1-95)")
    args = p.parse_args()

    report, annexes = load_config(args.config)
    inputs = [report] + [f for a in annexes for f in a.files]
    print(f"Arquivos de entrada: {len(inputs)}, {sum(f.stat().st_size for f in inputs) / 1_048_576:.1f} MB")
    for name, light in (("relatorio_completo.pdf", False), ("relatorio_leve.pdf", True)):
        out = args.out_dir / name
        pages = build(report, annexes, out, light, args.max_px, args.quality)
        print(f"{out}: {pages} páginas, {out.stat().st_size / 1_048_576:.1f} MB")
    pending = [f.name for a in annexes for f in a.missing]
    if pending:
        print("Pendentes (página 'A INCLUIR'):", ", ".join(pending))


if __name__ == "__main__":
    main()
