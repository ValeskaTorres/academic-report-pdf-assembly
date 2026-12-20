"""Gera um relatório e anexos FICTÍCIOS para demonstrar a montagem do PDF.

Nada aqui vem de um documento real: textos, nomes e imagens são inventados.
"""
from pathlib import Path
import random

from PIL import Image, ImageDraw
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "samples"
ANNEX_DIR = SAMPLES / "anexos"
W, H = A4
LOREM = ("Texto fictício de demonstração. Este parágrafo ocupa o lugar do conteúdo de um "
         "relatório acadêmico e não descreve nenhuma pesquisa real. ") * 4


def wrap(c, text, x, y, width, size=12, leading=18):
    """Escreve texto com quebra de linha simples e devolve o y final."""
    c.setFont("Helvetica", size)
    line = ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if c.stringWidth(trial, "Helvetica", size) > width:
            c.drawString(x, y, line)
            y -= leading
            line = word
        else:
            line = trial
    if line:
        c.drawString(x, y, line)
        y -= leading
    return y


def make_report(path: Path) -> None:
    """Relatório com elementos ABNT: capa, folha de rosto, resumo, sumário e seções.

    A numeração é contada desde a folha de rosto e impressa a partir da introdução
    (NBR 14724), no canto superior direito, a 2 cm da borda.
    """
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setTitle("Relatório final (fictício)")
    pages = [
        ("capa", ["INSTITUIÇÃO FICTÍCIA", "", "", "RELATÓRIO FINAL DE PESQUISA", "(exemplo)",
                  "", "", "Cidade Exemplo", "2026"]),
        ("rosto", ["Autor(a) Fictício(a)", "", "RELATÓRIO FINAL DE PESQUISA",
                   "Relatório apresentado à supervisão como requisito de conclusão."]),
        ("resumo", ["RESUMO", LOREM, "Palavras-chave: relatório; ABNT; documentação."]),
        ("sumario", ["SUMÁRIO", "1 INTRODUÇÃO ........................ 4",
                     "2 DESENVOLVIMENTO ................... 5",
                     "3 CONSIDERAÇÕES FINAIS .............. 7",
                     "REFERÊNCIAS ......................... 8",
                     "ANEXOS .............................. 9"]),
        ("texto", ["1 INTRODUÇÃO", LOREM]),
        ("texto", ["2 DESENVOLVIMENTO", "2.1 Atividades", LOREM]),
        ("texto", ["2.2 Produção", LOREM]),
        ("texto", ["3 CONSIDERAÇÕES FINAIS", LOREM]),
        ("texto", ["REFERÊNCIAS", "SOBRENOME, Nome. Título fictício. Cidade: Editora, 2023.",
                   "AUTORIA, Outra. Reportagem fictícia. Jornal Exemplo, 2023."]),
    ]
    for number, (kind, blocks) in enumerate(pages, start=1):
        y = H - 3 * cm
        centered = kind in ("capa", "rosto")
        for block in blocks:
            if centered:
                c.setFont("Helvetica-Bold", 12)
                c.drawCentredString(W / 2, y, block)
                y -= 1.2 * cm
            elif block.isupper() or block[:2].strip().replace(".", "").isdigit():
                c.setFont("Helvetica-Bold", 12)
                c.drawString(3 * cm, y, block)
                y -= 1 * cm
            else:
                y = wrap(c, block, 3 * cm, y, W - 5 * cm) - 0.5 * cm
        if number >= 5:  # número visível a partir da introdução
            c.setFont("Helvetica", 10)
            c.drawRightString(W - 2 * cm, H - 2 * cm, str(number - 1))
        c.showPage()
    c.save()


def make_photo(path: Path, seed: int, size=(3000, 2000)) -> None:
    """Imagem grande de propósito, para mostrar o efeito da compressão."""
    rnd = random.Random(seed)
    img = Image.new("RGB", size, (rnd.randint(150, 230),) * 3)
    draw = ImageDraw.Draw(img)
    for _ in range(400):
        x, y = rnd.randint(0, size[0]), rnd.randint(0, size[1])
        r = rnd.randint(20, 160)
        color = tuple(rnd.randint(0, 255) for _ in range(3))
        draw.ellipse([x - r, y - r, x + r, y + r], fill=color)
    # Ruído de sensor: deixa o PNG pesado como uma foto real de celular.
    noise = Image.effect_noise(size, 40).convert("RGB")
    img = Image.blend(img, noise, 0.25)
    draw = ImageDraw.Draw(img)
    draw.rectangle([40, 40, 1300, 200], fill="white")
    draw.text((60, 80), f"FOTO FICTICIA {seed}", fill="black", font_size=90)
    img.save(path)


def make_simple_pdf(path: Path, title: str, n_pages: int = 1) -> None:
    c = canvas.Canvas(str(path), pagesize=A4)
    for i in range(1, n_pages + 1):
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(W / 2, H - 5 * cm, title)
        y = wrap(c, LOREM, 3 * cm, H - 7 * cm, W - 6 * cm)
        c.setFont("Helvetica", 10)
        c.drawCentredString(W / 2, 2 * cm, f"{i}/{n_pages}")
        c.showPage()
    c.save()


def main() -> None:
    ANNEX_DIR.mkdir(parents=True, exist_ok=True)
    make_report(SAMPLES / "relatorio.pdf")
    for i in (1, 2, 3):
        make_photo(ANNEX_DIR / f"foto_{i:02d}.png", seed=i)
    make_photo(ANNEX_DIR / "cartaz.png", seed=10, size=(2000, 2800))
    make_simple_pdf(ANNEX_DIR / "programacao.pdf", "PROGRAMAÇÃO (fictícia)")
    make_simple_pdf(ANNEX_DIR / "certificado.pdf", "CERTIFICADO (fictício)")
    # certificado_seminario_2.pdf não é gerado de propósito: vira página "A INCLUIR".
    make_simple_pdf(ANNEX_DIR / "catalogo.pdf", "CATÁLOGO (fictício)", n_pages=12)
    print(f"Exemplos fictícios gerados em {SAMPLES}")


if __name__ == "__main__":
    main()
