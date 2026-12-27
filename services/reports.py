import csv
from html import escape
import io

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.graphics.shapes import Drawing, Rect, String, Line

from config.settings import CLASSES, NAMES, COLORS, LIMITATION, education


def safe_cell(value: object) -> object:
    if isinstance(value, str) and value.startswith(("=", "+", "-", "@", "\t", "\r")):
        return "'" + value
    return value


def results_csv(records: list[dict]) -> bytes:
    output = io.StringIO(newline="")
    fields = ["id", "filename", "checked_at", "source", "label", "model", "runtime",
              "width", "height", "format", "file_bytes", "seconds", *["score_" + k for k in CLASSES]]
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for result in records:
        row = {key: safe_cell(result.get(key, "")) for key in fields if not key.startswith("score_")}
        row.update({"score_" + k: result["scores"][k] for k in CLASSES})
        writer.writerow(row)
    return output.getvalue().encode("utf-8-sig")


def score_drawing(scores: dict) -> Drawing:
    chart = Drawing(470, 100)
    low, high = min(0, min(scores.values())) - .15, max(0, max(scores.values())) + .3
    axis = lambda v: 125 + 255 * (v - low) / (high - low)
    chart.add(Line(axis(0), 10, axis(0), 90, strokeColor=colors.HexColor("#C9D1C2")))
    for i, label in enumerate(CLASSES):
        y = 72 - i * 28
        chart.add(String(0, y + 3, NAMES[label], fontName="Helvetica", fontSize=9, fillColor=colors.HexColor("#3B2922")))
        x1, x2 = sorted([axis(0), axis(scores[label])])
        chart.add(Rect(x1, y, max(x2-x1, .5), 14, fillColor=colors.HexColor(COLORS[label]), strokeWidth=0))
        chart.add(String(405, y + 3, f"{scores[label]:.4f}", fontName="Helvetica", fontSize=9))
    return chart


def result_pdf(result: dict) -> bytes:
    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=A4, rightMargin=48, leftMargin=48,
                            topMargin=77, bottomMargin=48, title="KakaoScan - Hasil Pemeriksaan")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="BodyKakao", fontName="Helvetica", fontSize=9, leading=13, textColor=colors.HexColor("#3B2922"), spaceAfter=6))
    styles.add(ParagraphStyle(name="SmallKakao", parent=styles["BodyKakao"], fontSize=7.5, leading=10, textColor=colors.HexColor("#64715F")))
    styles.add(ParagraphStyle(name="TitleKakao", fontName="Times-Roman", fontSize=25, leading=28, textColor=colors.HexColor(COLORS[result["label"]]), spaceAfter=8))
    styles.add(ParagraphStyle(name="HeadingKakao", fontName="Helvetica-Bold", fontSize=10, leading=14, spaceBefore=8, spaceAfter=7, textColor=colors.HexColor("#315C3B")))
    p = lambda text, style="BodyKakao": Paragraph(escape(str(text)), styles[style])
    item = education()[result["label"]]
    story = [p("LAPORAN IDENTIFIKASI VISUAL", "SmallKakao"), p(NAMES[result["label"]], "TitleKakao"),
             p(item["status"] + "."), p(f'ID {result["id"]}  |  {result["checked_at"]}', "SmallKakao"), Spacer(1, 12)]
    with PILImage.open(io.BytesIO(result["preview"])) as photo:
        w, h = photo.size
    scale = min(205 / w, 180 / h)
    picture = Image(io.BytesIO(result["preview"]), width=w * scale, height=h * scale)
    metadata = [p(f'Berkas: {result["filename"]}'), p(f'Label: {result["label"]}'),
                p(f'Resolusi: {result["width"]} x {result["height"]} px'),
                p(f'Format: {result["format"]} | {result["file_bytes"] / 1024:.1f} KB'),
                p(f'Inferensi: {result["seconds"]:.3f} detik'), p(f'Sumber: {result["source"]}'),
                p(result["model"]), p('Runtime: ' + result["runtime"], "SmallKakao")]
    table = Table([[picture, metadata]], colWidths=[225, 274])
    table.setStyle(TableStyle([("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 0)]))
    story += [table, Spacer(1, 10), p("Skor keputusan SVM", "HeadingKakao"), score_drawing(result["scores"]),
              p("Decision score membandingkan keputusan classifier; bukan probabilitas atau persentase keyakinan.", "SmallKakao"),
              p("Informasi kondisi dan langkah berikutnya", "HeadingKakao"), p(item["description"])]
    for action in item["actions"]:
        story.append(p("- " + action))
    story += [p("Keterbatasan", "HeadingKakao"), p(LIMITATION, "SmallKakao"),
              p("Waktu inferensi mencakup ekstraksi fitur dan klasifikasi, di luar pemuatan awal model dan praproses citra.", "SmallKakao"),
              p("Referensi", "HeadingKakao")]
    for ref in item["references"]:
        story.append(Paragraph(f'<link href="{escape(ref["url"], quote=True)}">{escape(ref["title"])}</link>', styles["SmallKakao"]))

    def page(canvas, document):
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#17291F"))
        canvas.rect(0, A4[1]-60, A4[0], 60, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#E4CB94"))
        canvas.ellipse(48, A4[1]-44, 64, A4[1]-16, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Times-Roman", 21)
        canvas.drawString(76, A4[1]-36, "KakaoScan")
        canvas.setFont("Helvetica", 7)
        canvas.drawRightString(A4[0]-48, A4[1]-33, "COCOA INTELLIGENCE / LAPORAN PEMERIKSAAN")
        canvas.setFillColor(colors.HexColor("#7A8274"))
        canvas.setFont("Helvetica", 7)
        canvas.drawString(48, 26, "KakaoScan | Proyek UAS Deep Learning | Identifikasi awal berbasis citra")
        canvas.drawRightString(A4[0]-48, 26, str(document.page))
        canvas.restoreState()
    doc.build(story, onFirstPage=page, onLaterPages=page)
    return output.getvalue()
