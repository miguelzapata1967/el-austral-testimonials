"""
make_promo_qr.py - El Austral Consultant promotion QR codes
-----------------------------------------------------------
Reads the promotions from Scripts/promotions.js and makes:
  - one QR picture per promotion and language in Images/promo-qr/
  - one PDF (Promotions_QR_Codes.pdf) with a page per promotion,
    English QR on the left, Spanish QR on the right.

Each QR opens  https://www.elaustralconsultant.com/promotions.html?code=NUMBER
(or promotions_es.html), and the site sends the person straight to that
promotion's page.

Run from the repo folder:   python Scripts/make_promo_qr.py
Needs:  pip install qrcode[pil] reportlab
"""

import json
import re
from pathlib import Path

import qrcode
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas

SITE = "https://www.elaustralconsultant.com"
ROOT = Path(__file__).resolve().parent.parent
QR_DIR = ROOT / "Images" / "promo-qr"
PDF_OUT = ROOT / "Promotions_QR_Codes.pdf"

# Brand colours (same as the Checking Accounts Sheet / brand_style.py)
NAVY = colors.HexColor("#16294D")
GOLD_TEXT = colors.HexColor("#8A6D1B")
GOLD_LINE = colors.HexColor("#C9A227")
SUBTITLE = colors.HexColor("#44546E")
FOOTER_GREY = colors.HexColor("#69717F")


def read_promotions():
    """Pull the PROMOTIONS list out of promotions.js (it is written like JSON)."""
    js = (ROOT / "Scripts" / "promotions.js").read_text(encoding="utf-8")
    block = re.search(r"const PROMOTIONS = (\[.*?\n\]);", js, re.S).group(1)
    block = re.sub(r"//.*", "", block)                       # drop comments
    block = re.sub(r"^(\s*)(\w+):", r'\1"\2":', block, flags=re.M)  # keys -> "keys"
    block = re.sub(r",\s*([\]}])", r"\1", block)             # drop trailing commas
    return [p for p in json.loads(block) if p.get("active")]


def make_qr(url, path):
    """Save a high-error-correction QR picture (still scans if slightly damaged)."""
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=20, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    qr.make_image(fill_color="#16294D", back_color="white").save(path)


def draw_page(c, p, qr_en, qr_es):
    w, h = letter
    m = 0.75 * inch
    # Header: gold label, navy title
    c.setFillColor(GOLD_TEXT); c.setFont("Helvetica-Bold", 10.5)
    c.drawString(m, h - m, "E L   A U S T R A L   C O N S U L T A N T")
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 28)
    c.drawString(m, h - m - 40, f"Promotion / Promoción {p['code']}")
    c.setStrokeColor(GOLD_LINE); c.setLineWidth(1.5)
    c.line(m, h - m - 56, w - m, h - m - 56)

    # Two columns: English | Español
    col_w = (w - 2 * m) / 2
    for i, (lang, title, text, until, img, url) in enumerate([
        ("ENGLISH", p["title_en"], p["text_en"], p["until_en"], qr_en,
         f"{SITE}/promotions.html?code={p['code']}"),
        ("ESPAÑOL", p["title_es"], p["text_es"], p["until_es"], qr_es,
         f"{SITE}/promotions_es.html?code={p['code']}"),
    ]):
        x = m + i * col_w
        cx = x + col_w / 2
        top = h - m - 100
        c.setFillColor(GOLD_TEXT); c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(cx, top, lang)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 15)
        c.drawCentredString(cx, top - 24, title)
        size = 2.9 * inch
        c.drawImage(str(img), cx - size / 2, top - 44 - size, size, size)
        c.setFillColor(SUBTITLE); c.setFont("Helvetica", 10.5)
        # wrap the description into short lines
        words, line, y = text.split(), "", top - 64 - size
        for word in words:
            test = (line + " " + word).strip()
            if c.stringWidth(test, "Helvetica", 10.5) > col_w - 30:
                c.drawCentredString(cx, y, line); y -= 14; line = word
            else:
                line = test
        c.drawCentredString(cx, y, line)
        c.setFont("Helvetica-Bold", 10.5); c.setFillColor(NAVY)
        c.drawCentredString(cx, y - 20, until)
        c.setFont("Helvetica", 8.5); c.setFillColor(FOOTER_GREY)
        c.drawCentredString(cx, y - 38, url.replace("https://", ""))

    # Code box
    c.setFillColor(colors.HexColor("#F2F4F8"))
    c.rect(m, 1.55 * inch, w - 2 * m, 0.9 * inch, stroke=0, fill=1)
    c.setFillColor(NAVY); c.rect(m, 1.55 * inch, 4, 0.9 * inch, stroke=0, fill=1)
    c.setFont("Helvetica", 11); c.setFillColor(colors.HexColor("#1A2332"))
    c.drawString(m + 18, 2.15 * inch, "Scan the QR, or type the code on our Promotions page:")
    c.drawString(m + 18, 1.95 * inch, "Escanee el QR, o escriba el código en nuestra página de Promociones:")
    c.setFont("Helvetica-Bold", 22); c.setFillColor(GOLD_TEXT)
    c.drawRightString(w - m - 18, 1.88 * inch, p["code"])

    # Footer
    c.setFont("Helvetica", 8.5); c.setFillColor(FOOTER_GREY)
    c.drawString(m, 0.5 * inch, "El Austral Consultant · elaustralconsultant.com · 669-235-8990 · elaustralconsultant@gmail.com")
    c.drawRightString(w - m, 0.5 * inch, "Miguel Angel Zapata - CEO")


def main():
    QR_DIR.mkdir(parents=True, exist_ok=True)
    promos = read_promotions()
    c = canvas.Canvas(str(PDF_OUT), pagesize=letter)
    c.setTitle("El Austral Consultant - Promotion QR codes")
    for p in promos:
        qr_en = QR_DIR / f"promo_{p['code']}_en.png"
        qr_es = QR_DIR / f"promo_{p['code']}_es.png"
        make_qr(f"{SITE}/promotions.html?code={p['code']}", qr_en)
        make_qr(f"{SITE}/promotions_es.html?code={p['code']}", qr_es)
        draw_page(c, p, qr_en, qr_es)
        c.showPage()
    c.save()
    print(f"{len(promos)} promotion(s) -> {PDF_OUT.name} and {QR_DIR.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
